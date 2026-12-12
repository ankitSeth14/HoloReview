"""Regression tests for AI review quality, context awareness, and false-positive reduction."""

import asyncio
import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.ai.coordinator import AIReviewCoordinator
from app.ai.providers import LLMProvider, MockLLMProvider
from app.ai.quality import apply_finding_quality_guardrails, is_scalar_value_output
from app.main import create_app
from app.schemas.findings import Finding
from app.schemas.problem import ProblemInput


def _load_flawed_problem() -> ProblemInput:
    example_path = Path(__file__).resolve().parents[3] / "examples" / "flawed_problem.json"
    return ProblemInput.model_validate(json.loads(example_path.read_text(encoding="utf-8")))


class _CustomStatementProvider(LLMProvider):
    def __init__(self, statement_findings: list[dict]):
        super().__init__(model="custom-quality-test", max_retries=0)
        self._statement_findings = statement_findings

    @property
    def provider_name(self) -> str:
        return "custom-quality-test"

    async def _complete_json(self, *, schema_name: str, **kwargs) -> str:
        if schema_name == "StatementAuditOutput":
            return json.dumps({"findings": self._statement_findings})
        if schema_name == "EditorialReviewOutput":
            return json.dumps({"findings": []})
        if schema_name == "DifficultyCalibrationOutput":
            return json.dumps(
                {
                    "estimated_rating_range": "800-1100",
                    "band": "easy",
                    "confidence": 0.55,
                    "prerequisite_tags": ["greedy"],
                    "rationale": "Non-official estimate based on single-pass tracking.",
                }
            )
        return json.dumps({"edge_cases": []})


def test_max_pair_product_does_not_emit_irrelevant_tie_breaking_warning() -> None:
    problem = _load_flawed_problem()
    assert is_scalar_value_output(problem) is True

    result = asyncio.run(AIReviewCoordinator(provider=MockLLMProvider()).run(problem))
    assert not any(
        "tie-break" in f.title.lower() or "uniqueness" in f.title.lower()
        for f in result.findings
    )
    # Genuine contradiction (distinct elements with N=1 allowed) must remain.
    assert any("distinct elements" in f.title.lower() for f in result.findings)


def test_constructive_output_still_allows_tie_breaking_finding() -> None:
    problem = _load_flawed_problem().model_copy(
        update={
            "output_format": "Output two indices i and j (1 <= i < j <= N) achieving the maximum product."
        }
    )
    assert is_scalar_value_output(problem) is False

    result = asyncio.run(AIReviewCoordinator(provider=MockLLMProvider()).run(problem))
    assert any("tie-breaking" in f.title.lower() for f in result.findings)


def test_quality_guardrails_drop_tie_breaking_and_empty_evidence_and_cap_severity() -> None:
    problem = _load_flawed_problem()
    raw_findings = [
        Finding(
            id="f1",
            category="statement",
            severity="low",
            title="Missing tie-breaking rule",
            evidence="Output a single integer.",
            explanation="Specify tie-breaking in case multiple pairs achieve the max.",
            recommendation="Add tie-breaking.",
            source="ai",
            confidence=0.6,
            verification_status="ai_suggested",
        ),
        Finding(
            id="f2",
            category="statement",
            severity="high",
            title="Unsupported generic warning",
            evidence="   ",
            explanation="Claim without evidence.",
            recommendation="Review statement.",
            source="ai",
            confidence=0.8,
            verification_status="ai_suggested",
        ),
        Finding(
            id="f3",
            category="statement",
            severity="critical",
            title="Speculative wording concern",
            evidence="Given an array of N integers",
            explanation="Uncertain wording ambiguity.",
            recommendation="Clarify wording.",
            source="ai",
            confidence=0.35,
            verification_status="ai_suggested",
        ),
        Finding(
            id="f4",
            category="statement",
            severity="high",
            title="Constraint permits N = 1 for pair of distinct elements",
            evidence="1 <= N <= 200000; two distinct elements",
            explanation="Undefined when N = 1.",
            recommendation="Tighten lower bound to N >= 2.",
            source="ai",
            confidence=0.85,
            verification_status="ai_suggested",
        ),
    ]

    kept, notes = apply_finding_quality_guardrails(raw_findings, problem)

    titles = [f.title for f in kept]
    assert "Missing tie-breaking rule" not in titles
    assert "Unsupported generic warning" not in titles
    assert "Speculative wording concern" in titles
    assert "Constraint permits N = 1 for pair of distinct elements" in titles

    speculative = next(f for f in kept if f.title == "Speculative wording concern")
    assert speculative.severity == "medium"
    genuine = next(
        f for f in kept if f.title == "Constraint permits N = 1 for pair of distinct elements"
    )
    assert genuine.severity == "high"
    assert len(notes) == 3


def test_coordinator_filters_hallucinated_tie_breaking_from_llm_output() -> None:
    problem = _load_flawed_problem()
    provider = _CustomStatementProvider(
        [
            {
                "category": "statement",
                "severity": "medium",
                "title": "Uniqueness and tie-breaking not specified",
                "evidence": "Output a single integer",
                "explanation": "Multiple pairs could share the same maximum product.",
                "recommendation": "Specify tie-breaking.",
                "confidence": 0.6,
            }
        ]
    )
    result = asyncio.run(AIReviewCoordinator(provider=provider).run(problem))
    assert result.findings == []
    assert any("tie-breaking" in w.lower() for w in result.warnings)


def test_edge_cases_respect_non_negative_constraints() -> None:
    problem = _load_flawed_problem().model_copy(
        update={"constraints": "1 <= N <= 200000\n0 <= A_i <= 10^9"}
    )
    result = asyncio.run(AIReviewCoordinator(provider=MockLLMProvider()).run(problem))
    assert len(result.edge_cases) >= 1
    for case in result.edge_cases:
        assert "-" not in case.input_example
        assert "unverified against setter tests" in case.expected_issue.lower()


def test_missing_editorial_skips_editorial_reviewer_and_reports_completed_status() -> None:
    payload = json.loads(
        (Path(__file__).resolve().parents[3] / "examples" / "flawed_problem.json").read_text(
            encoding="utf-8"
        )
    )
    payload["editorial"] = None
    client = TestClient(create_app())
    response = client.post("/api/audit", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "completed"
    assert body["verification_metadata"]["static_engine_status"] == "completed"
    assert body["verification_metadata"]["ai_engine_status"] == "completed"
    assert body["verification_metadata"]["specialist_statuses"]["editorial_reviewer"] == "skipped"


def test_mock_difficulty_rationale_disclaims_non_calibrated_mock_rating() -> None:
    problem = _load_flawed_problem()
    result = asyncio.run(AIReviewCoordinator(provider=MockLLMProvider()).run(problem))
    assert result.difficulty is not None
    rationale = result.difficulty.rationale.lower()
    assert "not a calibrated llm rating" in rationale
    assert "not an official" in rationale
