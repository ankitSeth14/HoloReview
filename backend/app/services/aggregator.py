"""Result Aggregator and Finding Normaliser (Owner: Arya)."""

import re

from app.schemas.analysis import AIAnalysisResult, StaticAnalysisResult
from app.schemas.audit import AuditStatus, AuditSummary
from app.schemas.findings import Finding

_SEVERITY_ORDER = {
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 3,
    "info": 4,
}

_VERIFICATION_ORDER = {
    "verified_deterministic": 0,
    "heuristic_warning": 1,
    "requires_manual_verification": 2,
    "ai_suggested": 3,
}

_NORM_RE = re.compile(r"[^a-z0-9]+")


def _norm(text: str) -> str:
    return _NORM_RE.sub(" ", text.lower()).strip()


def _tokens(text: str) -> set[str]:
    return {tok for tok in _norm(text).split() if len(tok) >= 3}


def _are_duplicate_findings(primary: Finding, candidate: Finding) -> bool:
    if primary.category != candidate.category:
        return False
    p_title = _norm(primary.title)
    c_title = _norm(candidate.title)
    if p_title == c_title:
        return True
    p_tokens = _tokens(primary.title)
    c_tokens = _tokens(candidate.title)
    if not p_tokens or not c_tokens:
        return False
    # Use Jaccard similarity to avoid collapsing a specific finding into a short generic title.
    jaccard = len(p_tokens & c_tokens) / len(p_tokens | c_tokens)
    return jaccard >= 0.65


def _normalize_finding(finding: Finding) -> Finding:
    if finding.source == "ai":
        return finding.model_copy(update={"verification_status": "ai_suggested"})
    return finding


def merge_and_normalize_findings(
    static_findings: list[Finding],
    ai_findings: list[Finding],
) -> list[Finding]:
    """Merge static and AI findings, preferring static proof on duplicates."""
    kept: list[Finding] = []

    for finding in static_findings:
        normalized = _normalize_finding(finding)
        if not any(_are_duplicate_findings(existing, normalized) for existing in kept):
            kept.append(normalized)

    for finding in ai_findings:
        normalized = _normalize_finding(finding)
        if any(_are_duplicate_findings(existing, normalized) for existing in kept):
            continue
        kept.append(normalized)

    kept.sort(
        key=lambda item: (
            _SEVERITY_ORDER.get(item.severity, 99),
            0 if item.source == "static" else 1,
            _VERIFICATION_ORDER.get(item.verification_status, 99),
            -item.confidence,
            item.category,
            item.title.lower(),
        )
    )

    return [
        item.model_copy(update={"id": f"fnd_{idx:03d}"})
        for idx, item in enumerate(kept, start=1)
    ]


def build_summary(
    *,
    findings: list[Finding],
    status: AuditStatus,
    static_result: StaticAnalysisResult,
    ai_result: AIAnalysisResult,
) -> AuditSummary:
    counts_by_severity = {key: 0 for key in ("critical", "high", "medium", "low", "info")}
    counts_by_source = {"static": 0, "ai": 0}

    for finding in findings:
        counts_by_severity[finding.severity] = counts_by_severity.get(finding.severity, 0) + 1
        counts_by_source[finding.source] = counts_by_source.get(finding.source, 0) + 1

    if status == "failed":
        overall_verdict = "Audit Failed"
    elif counts_by_severity["critical"] > 0:
        overall_verdict = "Needs Revision"
    elif counts_by_severity["high"] > 0:
        overall_verdict = "Needs Attention"
    elif counts_by_severity["medium"] > 0:
        overall_verdict = "Minor Issues Found"
    elif status == "partial":
        overall_verdict = "Partial Audit Completed"
    else:
        overall_verdict = "Looks Good"

    overview_parts: list[str] = []
    if not findings:
        overview_parts.append("No issues were reported by the completed review passes.")
    else:
        top_severities = [
            f"{counts_by_severity[sev]} {sev}"
            for sev in ("critical", "high", "medium", "low", "info")
            if counts_by_severity[sev] > 0
        ]
        overview_parts.append(
            f"Identified {len(findings)} finding(s) ({', '.join(top_severities)}) across "
            f"{counts_by_source['static']} static and {counts_by_source['ai']} AI-suggested result(s)."
        )

    if status == "partial":
        overview_parts.append(
            f"Audit is partial (static: {static_result.status}, ai: {ai_result.status})."
        )
    elif status == "failed":
        overview_parts.append(
            f"Audit failed to produce usable results (static: {static_result.status}, ai: {ai_result.status})."
        )

    return AuditSummary(
        overall_verdict=overall_verdict,
        overview=" ".join(overview_parts),
        total_findings=len(findings),
        counts_by_severity=counts_by_severity,
        counts_by_source=counts_by_source,
    )


def build_recommendations(findings: list[Finding], max_items: int = 10) -> list[str]:
    seen: set[str] = set()
    recommendations: list[str] = []
    for finding in findings:
        rec = finding.recommendation.strip()
        if not rec:
            continue
        key = _norm(rec)
        if key in seen:
            continue
        seen.add(key)
        recommendations.append(rec)
        if len(recommendations) >= max_items:
            break
    return recommendations
