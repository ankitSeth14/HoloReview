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
        statement = str(data.get("statement", ""))
        constraints = str(data.get("constraints", ""))
        editorial = str(data.get("editorial", "") or "")
        algorithm = str(data.get("intended_algorithm", ""))
        time_c = str(data.get("expected_time_complexity", ""))

        if schema_name == "StatementAuditOutput":
            findings: list[dict[str, Any]] = []
            if "distinct" in statement.lower() and re.search(r"\b1\s*<=\s*n\b", constraints.lower()):
                findings.append(
                    {
                        "category": "statement",
                        "severity": "high",
                        "title": "Statement requires distinct elements while constraints permit N = 1",
                        "evidence": f"Statement mentions distinct elements; constraints include: {constraints[:180]}",
                        "explanation": "If N = 1 is allowed, a requirement involving two distinct elements is undefined or contradictory.",
                        "recommendation": "Clarify whether N >= 2 or explicitly define the expected output for N = 1.",
                        "confidence": 0.72,
                    }
                )
            if "multiple" not in statement.lower() and "tie" not in statement.lower():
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
                        "explanation": "The editorial states the high-level procedure without justifying why it handles all edge cases or why the complexity satisfies the limits.",
                        "recommendation": "Expand the editorial with a correctness sketch, edge-case handling, and explicit time/space complexity derivation.",
                        "confidence": 0.65,
                    }
                )
            if ("n^2" in time_c.lower() or "brute force" in algorithm.lower()) and "complexity" not in editorial.lower():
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
            lowered = f"{statement} {algorithm} {time_c}".lower()
            if "product" in lowered or "greedy" in lowered or "max" in lowered:
                tags.append("greedy")
            if "sort" in lowered:
                tags.append("sorting")
            if "10^9" in constraints or "overflow" in lowered:
                tags.append("integer arithmetic")
            if "dp" in lowered or "dynamic programming" in lowered:
                tags.append("dynamic programming")
            if "graph" in lowered or "tree" in lowered:
                tags.append("graphs")

            band = "easy"
            rating_range = "800-1100"
            if "dynamic programming" in tags or "graphs" in tags:
                band = "medium"
                rating_range = "1200-1600"

            return json.dumps(
                {
                    "estimated_rating_range": rating_range,
                    "band": band,
                    "confidence": 0.5,
                    "prerequisite_tags": tags[:6],
                    "rationale": (
                        "Mock estimate (not an official Codeforces or AtCoder rating): "
                        f"based on the declared complexity ({time_c or 'unspecified'}) and "
                        f"intended approach, the task appears to involve {', '.join(tags[:4])} "
                        "with low-to-moderate reasoning and implementation complexity."
                    ),
                }
            )

        if schema_name == "EdgeCaseAnalysisOutput":
            cases = [
                {
                    "title": "Minimum allowed input size",
                    "input_example": "1\n0",
                    "expected_issue": "Tests lower-bound handling when input size is at its minimum permitted value.",
                },
                {
                    "title": "Duplicate and zero values",
                    "input_example": "4\n0 0 0 0",
                    "expected_issue": "Exposes strict-inequality bugs, division-by-zero risks, or wrong initial sentinel values.",
                },
            ]
            if "-" in constraints:
                cases.append(
                    {
                        "title": "Extreme negative values",
                        "input_example": "3\n-1000000000 -1000000000 5",
                        "expected_issue": "Exposes solutions that ignore negative-times-negative products or initialize the answer to 0.",
                    }
                )
            return json.dumps({"edge_cases": cases})

        return json.dumps({})
