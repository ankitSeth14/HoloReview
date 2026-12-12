"""Audit Orchestrator (Owner: Arya).

Connects Ankit's `run_static_checks(problem)` with Arya's `AIReviewCoordinator`
through fault-isolated boundaries, normalizes outputs, and persists reports.
"""

import logging
import time
from collections.abc import Callable
from uuid import uuid4

from app.ai.coordinator import AIReviewCoordinator
from app.analysis.runner import run_static_checks
from app.core.exceptions import AIProviderError, BadRequestError
from app.schemas.analysis import (
    AIAnalysisResult,
    ComplexityAssessment,
    StaticAnalysisResult,
)
from app.schemas.audit import AuditResponse, AuditStatus, VerificationMetadata
from app.schemas.problem import AuditRequest, ProblemInput
from app.services.aggregator import (
    build_recommendations,
    build_summary,
    merge_and_normalize_findings,
)
from app.services.store import AuditStore

logger = logging.getLogger("holoreview.services.orchestrator")

StaticRunner = Callable[[ProblemInput], StaticAnalysisResult]


def _default_complexity_assessment(problem: ProblemInput, note: str) -> ComplexityAssessment:
    return ComplexityAssessment(
        expected_time_complexity=problem.expected_time_complexity,
        expected_space_complexity=problem.expected_space_complexity,
        verdict="unknown",
        notes=[note],
    )


def _derive_audit_status(
    *,
    include_static: bool,
    include_ai: bool,
    static_status: str,
    ai_status: str,
) -> AuditStatus:
    requested: list[str] = []
    if include_static:
        requested.append(static_status)
    if include_ai:
        requested.append(ai_status)

    if requested and all(status == "completed" for status in requested):
        return "completed"
    if any(status in {"completed", "partial"} for status in requested):
        return "partial"
    if all(status == "failed" for status in requested):
        return "failed"
    return "partial"


class AuditOrchestrator:
    """Runs static and AI engines, aggregates results, and enforces fault isolation."""

    def __init__(
        self,
        ai_coordinator: AIReviewCoordinator | None = None,
        static_runner: StaticRunner | None = None,
        store: AuditStore | None = None,
    ) -> None:
        self.ai_coordinator = ai_coordinator or AIReviewCoordinator()
        self.static_runner: StaticRunner = static_runner or run_static_checks
        self.store = store or AuditStore()

    def _run_static_safe(self, request: AuditRequest) -> StaticAnalysisResult:
        if not request.options.include_static:
            return StaticAnalysisResult(
                status="skipped",
                findings=[],
                complexity_assessment=_default_complexity_assessment(
                    request,
                    "Static analysis was skipped by request options.",
                ),
                warnings=["Static analysis skipped (include_static=false)."],
            )

        try:
            result = self.static_runner(request)
            if not isinstance(result, StaticAnalysisResult):
                raise TypeError(
                    f"Expected StaticAnalysisResult, got {type(result).__name__}."
                )
            return result
        except Exception as exc:
            logger.warning("Static analysis runner failed: %s", type(exc).__name__)
            return StaticAnalysisResult(
                status="failed",
                findings=[],
                complexity_assessment=_default_complexity_assessment(
                    request,
                    "Static analysis failed unexpectedly; manual verification recommended.",
                ),
                warnings=[f"Static analysis engine failed ({type(exc).__name__})."],
            )

    async def _run_ai_safe(self, request: AuditRequest) -> AIAnalysisResult:
        if not request.options.include_ai:
            return AIAnalysisResult(
                status="skipped",
                findings=[],
                difficulty=None,
                edge_cases=[],
                specialist_statuses={
                    "statement_auditor": "skipped",
                    "editorial_reviewer": "skipped",
                    "difficulty_calibrator": "skipped",
                    "edge_case_analyst": "skipped",
                },
                warnings=["AI analysis skipped (include_ai=false)."],
            )

        try:
            return await self.ai_coordinator.run(request)
        except Exception as exc:
            logger.warning("AI review coordinator failed: %s", type(exc).__name__)
            return AIAnalysisResult(
                status="failed",
                findings=[],
                difficulty=None,
                edge_cases=[],
                specialist_statuses={
                    "statement_auditor": "failed",
                    "editorial_reviewer": "failed",
                    "difficulty_calibrator": "failed",
                    "edge_case_analyst": "failed",
                },
                warnings=[f"AI analysis engine failed ({type(exc).__name__})."],
            )

    async def run_audit(self, request: AuditRequest) -> AuditResponse:
        if not request.options.include_static and not request.options.include_ai:
            raise BadRequestError(
                "At least one of options.include_static or options.include_ai must be true.",
                details=[
                    {
                        "field": "options",
                        "issue": "Both include_static and include_ai cannot be false.",
                    }
                ],
            )

        started = time.perf_counter()
        static_result = self._run_static_safe(request)
        ai_result = await self._run_ai_safe(request)

        # Per API_CONTRACT.md: return HTTP 502 only when include_static=false and AI fails.
        if (
            not request.options.include_static
            and request.options.include_ai
            and ai_result.status == "failed"
        ):
            reason = ai_result.warnings[0] if ai_result.warnings else "AI provider failed."
            raise AIProviderError(reason)

        overall_status = _derive_audit_status(
            include_static=request.options.include_static,
            include_ai=request.options.include_ai,
            static_status=static_result.status,
            ai_status=ai_result.status,
        )

        merged_findings = merge_and_normalize_findings(
            static_result.findings,
            ai_result.findings,
        )
        summary = build_summary(
            findings=merged_findings,
            status=overall_status,
            static_result=static_result,
            ai_result=ai_result,
        )
        recommendations = build_recommendations(merged_findings)
        duration_ms = int((time.perf_counter() - started) * 1000)

        audit = AuditResponse(
            audit_id=f"aud_{uuid4().hex[:8]}",
            status=overall_status,
            difficulty=ai_result.difficulty,
            summary=summary,
            findings=merged_findings,
            edge_cases=ai_result.edge_cases,
            complexity_assessment=static_result.complexity_assessment,
            recommendations=recommendations,
            verification_metadata=VerificationMetadata(
                static_engine_status=static_result.status,
                ai_engine_status=ai_result.status,
                specialist_statuses=ai_result.specialist_statuses,
                warnings=[*static_result.warnings, *ai_result.warnings],
                duration_ms=duration_ms,
            ),
        )
        self.store.save(audit)
        return audit

    def get_audit(self, audit_id: str) -> AuditResponse | None:
        return self.store.get(audit_id)
