import math
import re
from typing import Any, Optional

from .constraints import extract_bounds

OP_BUDGET = 10**8


def _get_max_n(constraints: str) -> Optional[tuple[str, float, str]]:
    bounds = extract_bounds(constraints)
    for _, variable, high, raw in bounds:
        if variable.lower() in {"n", "m", "len", "size"} and high is not None and high > 0:
            return variable, high, raw
    for _, variable, high, raw in bounds:
        if "[" not in variable and high is not None and high > 0:
            return variable, high, raw
    return None


def _estimate_ops(complexity: str, n: float) -> Optional[tuple[str, float]]:
    normalized = complexity.lower().replace(" ", "").replace("²", "^2").replace("³", "^3")
    if "2^n" in normalized or "2**n" in normalized:
        return "O(2^n)", float("inf") if n > 60 else float(2**int(n))
    if "n!" in normalized:
        return "O(n!)", float("inf") if n > 20 else float(math.factorial(int(n)))
    if "n^3" in normalized or "n**3" in normalized:
        return "O(n^3)", n**3
    if "n^2" in normalized or "n**2" in normalized or "n*n" in normalized:
        return "O(n^2)", n**2
    if "nlogn" in normalized or "n*logn" in normalized or "nlog(n)" in normalized:
        return "O(n log n)", n * math.log2(max(n, 2.0))
    if re.search(r"o\(n\)", normalized):
        return "O(n)", n
    return None


def estimate_operations(
    problem: dict[str, Any],
) -> Optional[tuple[str, float]]:
    max_n = _get_max_n((problem.get("constraints") or "").strip())
    complexity = (
        problem.get("expected_time_complexity")
        or problem.get("time_complexity")
        or ""
    ).strip()
    if not max_n or not complexity:
        return None
    return _estimate_ops(complexity, max_n[1])


def check_complexity(problem: dict[str, Any]) -> list[dict[str, Any]]:
    constraints = (problem.get("constraints") or "").strip()
    claimed = (
        problem.get("expected_time_complexity")
        or problem.get("time_complexity")
        or ""
    ).strip()
    findings: list[dict[str, Any]] = []

    if not claimed:
        return [
            {
                "category": "complexity",
                "severity": "low",
                "title": "Missing claimed time complexity",
                "evidence": "time complexity field is empty.",
                "explanation": "Cannot verify feasibility against constraints without a declared time complexity.",
                "recommendation": "Provide the intended time complexity (e.g., O(n) or O(n log n)).",
                "source": "static",
                "verification_status": "deterministic_check",
            }
        ]

    max_n = _get_max_n(constraints)
    estimate = estimate_operations(problem)
    if not max_n or not estimate:
        return findings

    label, operations = estimate
    budget = OP_BUDGET * float(problem.get("time_limit_seconds") or 1.0)
    if operations > budget:
        display = f"~{operations:.2e}" if math.isfinite(operations) else "> 10^18"
        variable, value, raw_bound = max_n
        findings.append(
            {
                "category": "complexity",
                "severity": "critical",
                "title": f"Claimed {label} complexity infeasible for {variable} <= {int(value):,}",
                "evidence": f"Constraint '{raw_bound}' with claimed time complexity '{claimed}' yields {display} operations.",
                "explanation": f"At {variable} = {int(value):,}, a {label} algorithm performs {display} operations, exceeding the estimated {budget:.0f}-operation budget.",
                "recommendation": f"Optimize the intended algorithm or reduce the upper bound of {variable}.",
                "source": "static",
                "verification_status": "deterministic_check",
            }
        )

    return findings
