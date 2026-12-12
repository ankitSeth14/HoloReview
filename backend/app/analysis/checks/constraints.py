import re
from typing import Any, Optional


def parse_number(raw: str) -> Optional[float]:
    value = raw.strip().replace(",", "").replace(" ", "").replace("−", "-")
    power = re.fullmatch(r"(-?\d+(?:\.\d+)?)\^(\d+)", value)
    if power:
        base = float(power.group(1))
        exponent = int(power.group(2))
        return (-1 if base < 0 else 1) * (abs(base) ** exponent)
    try:
        return float(value)
    except ValueError:
        return None


def extract_bounds(
    constraints_text: str,
) -> list[tuple[Optional[float], str, Optional[float], str]]:
    """Extract bounds from common inequalities such as ``1 <= n <= 200000``."""
    if not constraints_text:
        return []

    text = constraints_text.replace("≤", "<=").replace("−", "-")
    number = r"-?(?:\d+(?:,\d+)*(?:\.\d+)?(?:\^\d+)?|\d+(?:\.\d+)?e[+-]?\d+)"
    variable = r"[A-Za-z][A-Za-z0-9_\[\]]*"
    results: list[tuple[Optional[float], str, Optional[float], str]] = []

    range_pattern = re.compile(
        rf"({number})\s*<=?\s*({variable})\s*<=?\s*({number})"
    )
    for match in range_pattern.finditer(text):
        results.append(
            (
                parse_number(match.group(1)),
                match.group(2),
                parse_number(match.group(3)),
                match.group(0),
            )
        )

    upper_pattern = re.compile(rf"(?<!<=)\s*({variable})\s*<=?\s*({number})")
    captured_variables = {bound[1] for bound in results}
    for match in upper_pattern.finditer(text):
        variable_name = match.group(1)
        if variable_name not in captured_variables:
            results.append(
                (None, variable_name, parse_number(match.group(2)), match.group(0))
            )

    return results


def check_constraints(problem: dict[str, Any]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    constraints = (problem.get("constraints") or "").strip()
    if not constraints:
        return [
            {
                "category": "constraints",
                "severity": "critical",
                "title": "Missing problem constraints",
                "evidence": "constraints field is empty.",
                "explanation": "Without explicit input bounds, contestants cannot determine required time/space complexity or integer widths.",
                "recommendation": "Specify lower and upper bounds for all input variables and array elements.",
                "source": "static",
                "verification_status": "deterministic_check",
            }
        ]

    bounds = extract_bounds(constraints)
    if not bounds:
        return [
            {
                "category": "constraints",
                "severity": "medium",
                "title": "No parseable numeric bounds found in constraints",
                "evidence": constraints[:160],
                "explanation": "Static parser could not detect standard numeric inequalities (e.g., 1 <= n <= 200000).",
                "recommendation": "Express bounds using clear inequality notation so constraints are unambiguous.",
                "source": "static",
                "verification_status": "needs_manual_verification",
            }
        ]

    for low, variable, high, raw in bounds:
        if low is not None and high is not None and low > high:
            findings.append(
                {
                    "category": "constraints",
                    "severity": "critical",
                    "title": f"Inverted constraint bounds for '{variable}'",
                    "evidence": raw,
                    "explanation": f"Lower bound ({low:g}) is greater than upper bound ({high:g}), making the input domain empty.",
                    "recommendation": f"Fix the inequality for '{variable}' so lower bound <= upper bound.",
                    "source": "static",
                    "verification_status": "deterministic_check",
                }
            )

    return findings
