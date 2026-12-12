"""Deterministic post-validation quality and false-positive filtering (Owner: Arya).

Pure post-processing over structured AI findings — no extra LLM calls or agents.
"""

import re

from app.schemas.findings import Finding
from app.schemas.problem import ProblemInput

_SCALAR_OUTPUT_RE = re.compile(
    r"\b(single integer|one integer|single number|maximum (?:possible )?(?:sum|product|value|score|count|length)|"
    r"minimum (?:possible )?(?:sum|product|value|score|count|length)|number of ways|count of|total sum|total cost)\b",
    re.IGNORECASE,
)

_CONSTRUCTIVE_OUTPUT_RE = re.compile(
    r"\b(indices|index|pair of|subarray itself|sequence|permutation|order|path|subset|print any|any valid|which element)\b",
    re.IGNORECASE,
)

_TIE_BREAK_RE = re.compile(r"\b(tie[- ]?break(?:ing)?|uniqueness|unique output|multiple (?:answers|solutions|outputs))\b", re.IGNORECASE)


def is_scalar_value_output(problem: ProblemInput) -> bool:
    """Return True when the problem asks for a unique optimal/aggregate scalar value."""
    text = f"{problem.statement} {problem.output_format}"
    if _CONSTRUCTIVE_OUTPUT_RE.search(problem.output_format):
        return False
    return bool(_SCALAR_OUTPUT_RE.search(text))


def is_irrelevant_tie_break_finding(finding: Finding, problem: ProblemInput) -> bool:
    """Detect generic tie-breaking/uniqueness warnings on scalar optimization problems."""
    if finding.source != "ai" or finding.category != "statement":
        return False
    if not is_scalar_value_output(problem):
        return False
    combined = f"{finding.title} {finding.explanation}"
    return bool(_TIE_BREAK_RE.search(combined))


def apply_finding_quality_guardrails(
    findings: list[Finding],
    problem: ProblemInput,
) -> tuple[list[Finding], list[str]]:
    """Filter unsupported/irrelevant AI findings and calibrate severity vs confidence.

    Never drops valid high-confidence findings simply to reduce finding count.
    """
    kept: list[Finding] = []
    notes: list[str] = []
    dropped_empty_evidence = 0
    dropped_tie_break = 0
    downgraded_severity = 0

    for finding in findings:
        if not finding.evidence.strip() or not finding.explanation.strip():
            dropped_empty_evidence += 1
            continue

        if is_irrelevant_tie_break_finding(finding, problem):
            dropped_tie_break += 1
            continue

        adjusted = finding.model_copy(
            update={
                "source": "ai",
                "verification_status": "ai_suggested",
                "confidence": round(min(max(finding.confidence, 0.0), 1.0), 3),
            }
        )

        # Do not emit critical/high severity for uncertain AI guesses.
        if adjusted.confidence < 0.5 and adjusted.severity in {"critical", "high"}:
            adjusted = adjusted.model_copy(update={"severity": "medium"})
            downgraded_severity += 1

        kept.append(adjusted)

    if dropped_empty_evidence:
        notes.append(
            f"Filtered {dropped_empty_evidence} AI finding(s) lacking supporting evidence or explanation."
        )
    if dropped_tie_break:
        notes.append(
            f"Filtered {dropped_tie_break} irrelevant tie-breaking warning(s) for scalar output problem."
        )
    if downgraded_severity:
        notes.append(
            f"Downgraded severity on {downgraded_severity} low-confidence AI finding(s) (confidence < 0.5)."
        )

    return kept, notes
