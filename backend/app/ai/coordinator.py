"""Central AI Review Coordinator (Owner: Arya).

Coordinates the four bounded AI specialist passes over a single LLMProvider:
  1. statement_auditor
  2. editorial_reviewer (skipped cleanly when editorial is empty)
  3. difficulty_calibrator
  4. edge_case_analyst
"""

import asyncio
import logging
import re
from collections.abc import Awaitable, Callable
from typing import Any

from app.ai.providers.base import LLMProvider
from app.ai.providers.factory import create_llm_provider
from app.ai.quality import apply_finding_quality_guardrails
from app.ai.specialists import (
    run_difficulty_calibrator,
    run_edge_case_analyst,
    run_editorial_reviewer,
    run_statement_auditor,
)
from app.core.exceptions import AIProviderError, AIProviderNotConfiguredError
from app.schemas.analysis import AIAnalysisResult, DifficultyAssessment, EngineStatus
from app.schemas.findings import EdgeCase, Finding
from app.schemas.problem import ProblemInput

logger = logging.getLogger("holoreview.ai.coordinator")

_NORM_RE = re.compile(r"[^a-z0-9]+")


def _norm_key(text: str) -> str:
    return _NORM_RE.sub(" ", text.lower()).strip()


def _deduplicate_ai_findings(findings: list[Finding]) -> list[Finding]:
    """Deduplicate identical/near-identical AI findings while enforcing honest tagging."""
    best_by_key: dict[tuple[str, str], Finding] = {}
    for finding in findings:
        normalized = finding.model_copy(
            update={"source": "ai", "verification_status": "ai_suggested"}
        )
        key = (normalized.category, _norm_key(normalized.title))
        existing = best_by_key.get(key)
        if existing is None or normalized.confidence > existing.confidence:
            best_by_key[key] = normalized
    return list(best_by_key.values())


def _deduplicate_edge_cases(edge_cases: list[EdgeCase]) -> list[EdgeCase]:
    seen: set[tuple[str, str]] = set()
    result: list[EdgeCase] = []
    for case in edge_cases:
        key = (_norm_key(case.title), case.input_example.strip())
        if key in seen:
            continue
        seen.add(key)
        result.append(case.model_copy(update={"source": "ai"}))
    return result


class AIReviewCoordinator:
    """Coordinates bounded AI specialist passes with fault isolation and strict validation."""

    def __init__(
        self,
        provider: LLMProvider | None = None,
        *,
        overall_timeout_seconds: float | None = None,
    ) -> None:
        self._injected_provider = provider
        self._overall_timeout_seconds = overall_timeout_seconds

    def _resolve_provider(self) -> LLMProvider:
        if self._injected_provider is not None:
            if not self._injected_provider.is_configured:
                raise AIProviderNotConfiguredError(
                    f"AI provider '{self._injected_provider.provider_name}' is not configured."
                )
            return self._injected_provider
        return create_llm_provider()

    async def _run_specialist(
        self,
        name: str,
        fn: Callable[[], Awaitable[Any]],
    ) -> tuple[str, Any, Exception | None]:
        try:
            result = await fn()
            return name, result, None
        except Exception as exc:
            return name, None, exc

    async def run(self, problem: ProblemInput) -> AIAnalysisResult:
        """Execute all applicable specialist passes and return a validated AIAnalysisResult."""
        specialist_statuses: dict[str, EngineStatus] = {
            "statement_auditor": "skipped",
            "editorial_reviewer": "skipped",
            "difficulty_calibrator": "skipped",
            "edge_case_analyst": "skipped",
        }
        warnings: list[str] = []

        try:
            provider = self._resolve_provider()
        except AIProviderNotConfiguredError as exc:
            logger.info("AI review skipped (not configured): %s", exc.message)
            return AIAnalysisResult(
                status="skipped",
                findings=[],
                difficulty=None,
                edge_cases=[],
                specialist_statuses=specialist_statuses,
                warnings=[f"AI provider is not configured: {exc.message}"],
            )

        has_editorial = bool(problem.editorial and problem.editorial.strip())
        tasks: list[Awaitable[tuple[str, Any, Exception | None]]] = [
            self._run_specialist(
                "statement_auditor",
                lambda: run_statement_auditor(problem, provider),
            ),
            self._run_specialist(
                "difficulty_calibrator",
                lambda: run_difficulty_calibrator(problem, provider),
            ),
            self._run_specialist(
                "edge_case_analyst",
                lambda: run_edge_case_analyst(problem, provider),
            ),
        ]
        if has_editorial:
            tasks.append(
                self._run_specialist(
                    "editorial_reviewer",
                    lambda: run_editorial_reviewer(problem, provider),
                )
            )
        else:
            specialist_statuses["editorial_reviewer"] = "skipped"
            warnings.append("Editorial reviewer skipped because no editorial was provided.")

        timeout_budget = self._overall_timeout_seconds
        if timeout_budget is None:
            timeout_budget = provider.timeout_seconds * (provider.max_retries + 1) + 5.0

        try:
            outcomes = await asyncio.wait_for(
                asyncio.gather(*tasks),
                timeout=timeout_budget,
            )
        except asyncio.TimeoutError:
            logger.warning("AI review coordinator timed out after %.2fs", timeout_budget)
            for name in ("statement_auditor", "difficulty_calibrator", "edge_case_analyst"):
                specialist_statuses[name] = "failed"
            if has_editorial:
                specialist_statuses["editorial_reviewer"] = "failed"
            return AIAnalysisResult(
                status="failed",
                findings=[],
                difficulty=None,
                edge_cases=[],
                specialist_statuses=specialist_statuses,
                warnings=[
                    *warnings,
                    f"AI review coordinator timed out after {timeout_budget:.1f}s.",
                ],
            )

        raw_findings: list[Finding] = []
        raw_edge_cases: list[EdgeCase] = []
        difficulty: DifficultyAssessment | None = None
        completed_count = 0
        failed_count = 0

        for name, value, error in outcomes:
            if error is not None:
                specialist_statuses[name] = "failed"
                failed_count += 1
                if isinstance(error, AIProviderError):
                    warnings.append(f"Specialist '{name}' failed: {error.message}")
                    logger.warning("Specialist '%s' failed: %s", name, error.message)
                else:
                    warnings.append(
                        f"Specialist '{name}' failed unexpectedly ({type(error).__name__})."
                    )
                    logger.warning(
                        "Specialist '%s' raised %s",
                        name,
                        type(error).__name__,
                    )
                continue

            specialist_statuses[name] = "completed"
            completed_count += 1

            if name in {"statement_auditor", "editorial_reviewer"} and isinstance(value, list):
                raw_findings.extend(value)
            elif name == "difficulty_calibrator" and isinstance(value, DifficultyAssessment):
                difficulty = value
            elif name == "edge_case_analyst" and isinstance(value, list):
                raw_edge_cases.extend(value)

        findings = _deduplicate_ai_findings(raw_findings)
        findings, quality_notes = apply_finding_quality_guardrails(findings, problem)
        warnings.extend(quality_notes)
        edge_cases = _deduplicate_edge_cases(raw_edge_cases)

        if completed_count == 0 and failed_count > 0:
            overall_status: EngineStatus = "failed"
        elif failed_count > 0:
            overall_status = "partial"
        elif completed_count > 0:
            overall_status = "completed"
        else:
            overall_status = "skipped"

        if provider.provider_name == "mock":
            warnings.append(
                "AI analysis used deterministic MockLLMProvider (not a live LLM review)."
            )

        return AIAnalysisResult(
            status=overall_status,
            findings=findings,
            difficulty=difficulty,
            edge_cases=edge_cases,
            specialist_statuses=specialist_statuses,
            warnings=warnings,
        )
