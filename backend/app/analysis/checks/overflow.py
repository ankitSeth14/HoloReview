from typing import Any

from .constraints import extract_bounds

INT32_MAX = 2_147_483_647
INT64_MAX = 9_223_372_036_854_775_807


def check_overflow(problem: dict[str, Any]) -> list[dict[str, Any]]:
    constraints = (problem.get("constraints") or "").strip()
    statement = (problem.get("statement") or "").lower()
    if not constraints:
        return []

    max_n = None
    n_raw = ""
    max_value = None
    value_raw = ""
    for low, variable, high, raw in extract_bounds(constraints):
        if variable.lower() in {"n", "m", "len", "size"} and high is not None:
            max_n, n_raw = high, raw
        elif (
            "[" in variable
            or "_" in variable
            or variable.lower() in {"a", "arr", "x", "val", "v", "w"}
        ):
            candidates = [abs(bound) for bound in (low, high) if bound is not None]
            if candidates:
                max_value, value_raw = max(candidates), raw

    if max_n is None or max_value is None:
        return []

    aggregate_keywords = ("sum", "total", "subarray", "prefix", "cost", "score", "distance")
    mentions_sum = any(keyword in statement for keyword in aggregate_keywords)
    mentions_product = "product" in statement
    possible_magnitudes = []
    if mentions_sum or not mentions_product:
        possible_magnitudes.append(max_n * max_value)
    if mentions_product:
        possible_magnitudes.append(max_value**2)
    maximum_magnitude = max(possible_magnitudes)
    if maximum_magnitude <= INT32_MAX:
        return []

    if maximum_magnitude > INT64_MAX:
        title = "Potential 64-bit signed integer overflow"
        evidence = f"Bounds '{n_raw}' and '{value_raw}' allow a computed magnitude up to {maximum_magnitude:.2e} (> 9.22e18)."
        explanation = "Even 64-bit signed integers can overflow at this magnitude without modulo or arbitrary-precision arithmetic."
        recommendation = "Specify a modulo, tighten bounds, or explicitly note that wider or arbitrary-precision arithmetic is required."
    else:
        title = "32-bit signed integer overflow risk"
        evidence = f"Bounds '{n_raw}' and '{value_raw}' allow a computed magnitude up to {maximum_magnitude:.2e} (exceeds 32-bit max 2.15e9)."
        explanation = f"The bounded computation may reach {maximum_magnitude:.2e}, which overflows 32-bit signed integers."
        recommendation = "Ensure the reference solution and editorial explicitly use 64-bit integers."

    return [
        {
            "category": "overflow",
            "severity": "high",
            "title": title,
            "evidence": evidence,
            "explanation": explanation,
            "recommendation": recommendation,
            "source": "static",
            "verification_status": (
                "deterministic_check"
                if mentions_sum or mentions_product
                else "needs_manual_verification"
            ),
        }
    ]
