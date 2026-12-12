"""Shared engine output schemas (PROTECTED CONTRACT)."""

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.findings import EdgeCase, Finding

EngineStatus = Literal["completed", "partial", "failed", "skipped"]
ComplexityVerdict = Literal["ok", "borderline", "likely_tle", "unknown"]


class ComplexityAssessment(BaseModel):
    expected_time_complexity: str
    expected_space_complexity: str
    estimated_max_operations: int | None = None
    time_limit_budget_ops: int | None = None
    verdict: ComplexityVerdict = "unknown"
    notes: list[str] = Field(default_factory=list)


class DifficultyAssessment(BaseModel):
    estimated_rating_range: str
    band: Literal["beginner", "easy", "medium", "hard", "expert", "unknown"] = "unknown"
    confidence: float = Field(..., ge=0.0, le=1.0)
    prerequisite_tags: list[str] = Field(default_factory=list)
    rationale: str = ""


class StaticAnalysisResult(BaseModel):
    """Return contract for Ankit's run_static_checks(problem)."""

    status: EngineStatus = "completed"
    findings: list[Finding] = Field(default_factory=list)
    complexity_assessment: ComplexityAssessment
    warnings: list[str] = Field(default_factory=list)


class AIAnalysisResult(BaseModel):
    """Return contract for Arya's AIReviewCoordinator.run(problem)."""

    status: EngineStatus = "completed"
    findings: list[Finding] = Field(default_factory=list)
    difficulty: DifficultyAssessment | None = None
    edge_cases: list[EdgeCase] = Field(default_factory=list)
    specialist_statuses: dict[str, EngineStatus] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
