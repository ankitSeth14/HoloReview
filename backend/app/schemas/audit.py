"""Shared API response and error schemas (PROTECTED CONTRACT)."""

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.analysis import ComplexityAssessment, DifficultyAssessment, EngineStatus
from app.schemas.findings import EdgeCase, Finding

AuditStatus = Literal["completed", "partial", "failed"]


class AuditSummary(BaseModel):
    overall_verdict: str
    overview: str
    total_findings: int
    counts_by_severity: dict[str, int] = Field(default_factory=dict)
    counts_by_source: dict[str, int] = Field(default_factory=dict)


class VerificationMetadata(BaseModel):
    static_engine_status: EngineStatus = "skipped"
    ai_engine_status: EngineStatus = "skipped"
    specialist_statuses: dict[str, EngineStatus] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    )
    duration_ms: int = 0


class AuditResponse(BaseModel):
    """HTTP response body for POST /api/audit and GET /api/audit/{audit_id}."""

    audit_id: str
    status: AuditStatus
    difficulty: DifficultyAssessment | None = None
    summary: AuditSummary
    findings: list[Finding] = Field(default_factory=list)
    edge_cases: list[EdgeCase] = Field(default_factory=list)
    complexity_assessment: ComplexityAssessment
    recommendations: list[str] = Field(default_factory=list)
    verification_metadata: VerificationMetadata


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    service: str = "holoreview-backend"
    version: str = "0.1.0"
    ai_provider_configured: bool = False
    ai_provider: str = "mock"


class ErrorDetail(BaseModel):
    field: str | None = None
    issue: str


class ErrorResponse(BaseModel):
    error_code: str
    message: str
    details: list[ErrorDetail] = Field(default_factory=list)
    request_id: str
