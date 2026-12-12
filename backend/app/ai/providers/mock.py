"""Deterministic MockLLMProvider for offline development and testing (Owner: Arya)."""

import json
import re
from typing import Any

from app.ai.providers.base import LLMProvider

_PROBLEM_DATA_RE = re.compile(r"<problem_data>(.*?)</problem_data>", re.DOTALL)


def _extract_problem_json(user_prompt: str) -> dict[str, Any]:
    match = _PROBLEM_DATA_RE.search(user_prompt)
    if not match:
        return {}
    raw = match.group(1).strip()
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else {}
    except json.JSONDecodeError:
        return {}


class MockLLMProvider(LLMProvider):
    """Deterministic offline provider that returns schema-valid responses without API calls.

    Intended strictly for local development and automated tests (`LLM_PROVIDER=mock`).
    Never claims deterministic verification or inspection of hidden test suites.
    """

    def __init__(
        self,
        *,
        model: str = "mock-deterministic-v1",
        timeout_seconds: float = 30.0,
        max_response_bytes: int = 131_072,
        max_retries: int = 1,
        temperature: float = 0.0,
    ) -> None:
        super().__init__(
            model=model,
            timeout_seconds=timeout_seconds,
            max_response_bytes=max_response_bytes,
            max_retries=max_retries,
            temperature=temperature,
        )

    @property
    def provider_name(self) -> str:
        return "mock"

    async def _complete_json(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        schema_name: str,
        schema_json: dict[str, Any],
    ) -> str:
        data = _extract_problem_json(user_prompt)
        title = str(data.get("title", ""))
        statement = str(data.get("statement", ""))
        constraints = str(data.get("constraints", ""))
        editorial = str(data.get("editorial", "") or "")
        algorithm = str(data.get("intended_algorithm", ""))
        time_c = str(data.get("expected_time_complexity", ""))
        lower_constraints = constraints.lower()
        lower_stmt = f"{title} {statement}".lower()

        if schema_name == "StatementAuditOutput":
            findings: list[dict[str, Any]] = []
            if "distinct" in lower_stmt and re.search(r"\b1\s*<=\s*n\b", lower_constraints):
                findings.append(
                    {
                        "category": "statement",
                        "severity": "high",
                        "title": "Statement requires distinct elements while constraints permit N = 1",
                        "evidence": f"Statement excerpt: {statement[:180]} | Constraints: {constraints[:180]}",
                        "explanation": "If N = 1 is allowed, a requirement involving two distinct elements is undefined or contradictory.",
                        "recommendation": "Clarify whether N >= 2 or explicitly define the expected output for N = 1.",
                        "confidence": 0.72,
                    }
                )
            if "subarray" in lower_stmt and "non-empty" in lower_stmt and "all negative" not in lower_stmt:
                findings.append(
                    {
                        "category": "statement",
                        "severity": "low",
                        "title": "Confirm non-empty subarray behavior on all-negative inputs is clear",
                        "evidence": f"Statement excerpt: {statement[:220]}",
                        "explanation": "Mock review: solvers often confuse maximum non-empty subarray sum with allowing an empty subarray (answer 0) when all values are negative.",
                        "recommendation": "Keep 'non-empty' emphasized and consider illustrating an all-negative case in the statement or samples.",
                        "confidence": 0.55,
                    }
                )
            if "multiple" not in lower_stmt and "tie" not in lower_stmt:
                findings.append(
                    {
                        "category": "statement",
                        "severity": "low",
                        "title": "Check whether uniqueness or tie-breaking assumptions are stated",
                        "evidence": f"Statement excerpt: {statement[:180]}",
                        "explanation": "Mock review: verify whether the problem requires specifying uniqueness or tie-breaking behavior.",
                        "recommendation": "Confirm the output is uniquely defined or add an explicit tie-breaking rule.",
                        "confidence": 0.45,
                    }
                )
            return json.dumps({"findings": findings})

        if schema_name == "EditorialReviewOutput":
            findings = []
            if len(editorial.strip()) < 160:
                findings.append(
                    {
                        "category": "editorial",
                        "severity": "medium",
                        "title": "Editorial appears brief and omits correctness justification",
                        "evidence": f"Editorial excerpt: {editorial[:180]}",
                        "explanation": "The editorial states the high-level procedure without justifying why it handles all edge cases or why the proof holds.",
                        "recommendation": "Expand the editorial with a correctness sketch, edge-case handling, and explicit time/space complexity derivation.",
                        "confidence": 0.65,
                    }
                )
            if (
                "n^2" in time_c.lower()
                or "n²" in time_c.lower()
                or "brute force" in algorithm.lower()
            ) and "complexity" not in editorial.lower():
                findings.append(
                    {
                        "category": "editorial",
                        "severity": "medium",
                        "title": "Editorial does not justify time or space complexity against limits",
                        "evidence": f"Intended algorithm: {algorithm[:160]}; expected time complexity: {time_c}",
                        "explanation": "Without checking worst-case operations against the time limit, the editorial may mislead solvers into implementing an approach that times out.",
                        "recommendation": "Add a complexity analysis section comparing the intended solution with the problem constraints.",
                        "confidence": 0.6,
                    }
                )
            return json.dumps({"findings": findings})

        if schema_name == "DifficultyCalibrationOutput":
            tags = ["implementation"]
            lowered = f"{title} {statement} {algorithm} {time_c}".lower()
            if "subarray" in lowered or "kadane" in lowered:
                tags.append("dynamic programming")
                tags.append("prefix sums")
            elif "product" in lowered or "greedy" in lowered or "max" in lowered:
                tags.append("greedy")
            if "sort" in lowered:
                tags.append("sorting")
            if "10^9" in constraints or "overflow" in lowered:
                tags.append("integer arithmetic")
            if "dp" in lowered or "dynamic programming" in lowered:
                if "dynamic programming" not in tags:
                    tags.append("dynamic programming")
            if "graph" in lowered or "tree" in lowered:
                tags.append("graphs")

            band = "easy"
            rating_range = "800-1100"
            if "dynamic programming" in tags or "graphs" in tags:
                band = "easy" if "subarray" in lowered else "medium"
                rating_range = "900-1200" if "subarray" in lowered else "1200-1600"

            return json.dumps(
                {
                    "estimated_rating_range": rating_range,
                    "band": band,
                    "confidence": 0.5,
                    "prerequisite_tags": tags[:6],
                    "rationale": (
                        "Mock estimate (not an official Codeforces or AtCoder rating): "
                        f"based on the declared complexity ({time_c or 'unspecified'}), "
                        f"constraints, and intended approach, the problem involves {', '.join(tags[:4])} "
                        "with low-to-moderate reasoning and implementation complexity. "
                        "Re-run with a live configured LLM for deeper calibration."
                    ),
                }
            )

        if schema_name == "EdgeCaseAnalysisOutput":
            min_n_is_two = bool(re.search(r"\b2\s*<=\s*n\b", lower_constraints))
            if min_n_is_two:
                cases = [
                    {
                        "title": "Minimum allowed input size (N = 2)",
                        "input_example": "2\n-5 3",
                        "expected_issue": "Potential boundary case (unverified against setter tests): exposes off-by-one loops or wrong initialization when only two elements exist.",
                    }
                ]
            else:
                cases = [
                    {
                        "title": "Single-element input (N = 1)",
                        "input_example": "1\n-5",
                        "expected_issue": "Potential boundary case (unverified against setter tests): exposes initialization to 0 or assumptions requiring two elements.",
                    }
                ]

            if "subarray" in lower_stmt and "-" in constraints:
                cases.append(
                    {
                        "title": "All-negative array for non-empty subarray",
                        "input_example": "4\n-10 -3 -7 -20",
                        "expected_issue": "Potential bug (unverified against setter tests): solutions that reset running sum or best answer to 0 wrongly output 0 instead of -3.",
                    }
                )
            elif "-" in constraints:
                cases.append(
                    {
                        "title": "Extreme negative values",
                        "input_example": "3\n-1000000000 -1000000000 5",
                        "expected_issue": "Potential bug (unverified against setter tests): exposes solutions that ignore negative-times-negative products or initialize the answer to 0.",
                    }
                )

            cases.append(
                {
                    "title": "Duplicate and zero values",
                    "input_example": "4\n0 0 0 0",
                    "expected_issue": "Potential bug (unverified against setter tests): exposes strict-inequality bugs or wrong initial sentinel values.",
                }
            )
            return json.dumps({"edge_cases": cases})

        return json.dumps({})
