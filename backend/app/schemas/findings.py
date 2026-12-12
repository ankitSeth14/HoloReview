"""Shared finding and edge-case schemas (PROTECTED CONTRACT)."""

from typing import Literal

from pydantic import BaseModel, Field

FindingCategory = Literal[
    "statement",
    "constraints",
    "complexity",
    "overflow",
    "samples",
    "editorial",
    "edge_case",
    "technical_risk",
]

FindingSeverity = Literal["critical", "high", "medium", "low", "info"]

FindingSource = Literal["static", "ai"]

VerificationStatus = Literal[
    "verified_deterministic",
    "heuristic_warning",
    "requires_manual_verification",
    "ai_suggested",
]


class Finding(BaseModel):
    """Normalized audit finding emitted by either static analysis or AI specialists."""

    id: str = Field(..., min_length=1)
    category: FindingCategory
    severity: FindingSeverity
    title: str = Field(..., min_length=1, max_length=300)
    evidence: str = Field(..., max_length=4_000)
    explanation: str = Field(..., max_length=4_000)
    recommendation: str = Field(..., max_length=4_000)
    source: FindingSource
    confidence: float = Field(..., ge=0.0, le=1.0)
    verification_status: VerificationStatus


class EdgeCase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    input_example: str = Field(..., max_length=2_000)
    expected_issue: str = Field(..., max_length=1_000)
    source: FindingSource = "ai"
