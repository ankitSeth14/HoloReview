"""Standalone entry point for deterministic static analysis."""

import math
import re
from typing import Any

from app.analysis.checks import (
    check_complexity,
    check_constraints,
    check_overflow,
    check_samples,
)
from app.analysis.checks.complexity import OP_BUDGET, estimate_operations
from app.schemas.analysis import ComplexityAssessment, StaticAnalysisResult
from app.schemas.findings import Finding
from app.schemas.problem import ProblemInput


_VERIFICATION_STATUS = {
    "deterministic_check": "verified_deterministic",
    "needs_manual_verification": "requires_manual_verification",
}


def _finding_id(finding: dict[str, Any], index: int) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", finding["title"].lower()).strip("-")
    return f"static-{finding['category']}-{slug[:48]}-{index}"


def run_static_checks(problem: ProblemInput) -> StaticAnalysisResult:
    """Run deterministic checks without executing untrusted code or using an AI provider."""
    data = problem.model_dump()
    raw_findings = [
        finding
        for check in (
            check_constraints,
            check_complexity,
            check_overflow,
            check_samples,
        )
        for finding in check(data)
    ]

    findings = [
        Finding(
            **{
                **finding,
                "id": _finding_id(finding, index),
                "confidence": (
                    1.0
                    if finding["verification_status"] == "deterministic_check"
                    else 0.7
                ),
                "verification_status": _VERIFICATION_STATUS[
                    finding["verification_status"]
                ],
            }
        )
        for index, finding in enumerate(raw_findings, start=1)
    ]

    estimate = estimate_operations(data)
    budget = int(OP_BUDGET * problem.time_limit_seconds)
    if estimate is None:
        estimated_ops = None
        verdict = "unknown"
    else:
        _, operations = estimate
        estimated_ops = (
            int(operations)
            if math.isfinite(operations) and operations <= 2**63 - 1
            else None
        )
        verdict = "likely_tle" if operations > budget else "ok"

    return StaticAnalysisResult(
        status="completed",
        findings=findings,
        complexity_assessment=ComplexityAssessment(
            expected_time_complexity=problem.expected_time_complexity,
            expected_space_complexity=problem.expected_space_complexity,
            estimated_max_operations=estimated_ops,
            time_limit_budget_ops=budget,
            verdict=verdict,
            notes=[] if estimate is not None else ["Could not estimate operations from the declared complexity and constraints."],
        ),
        warnings=[],
    )
