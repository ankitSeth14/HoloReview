from typing import Any


def check_samples(problem: dict[str, Any]) -> list[dict[str, Any]]:
    samples = problem.get("samples") or []
    if not samples or any(
        not (sample.get("input") or "").strip()
        or not (sample.get("output") or "").strip()
        for sample in samples
    ):
        return [
            {
                "category": "samples",
                "severity": "high",
                "title": "Missing sample input or sample output",
                "evidence": (
                    "No sample input/output pairs are present."
                    if not samples
                    else "One or more sample pairs have empty input or output."
                ),
                "explanation": "At least one complete sample input/output pair is required to clarify I/O format and problem semantics.",
                "recommendation": "Add at least one valid sample input and its corresponding expected output.",
                "source": "static",
                "verification_status": "deterministic_check",
            }
        ]

    return []
