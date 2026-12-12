"""Internal Pydantic schemas for AI specialist structured outputs (Owner: Arya)."""

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.analysis import DifficultyAssessment
from app.schemas.findings import EdgeCase, Finding, FindingCategory, FindingSeverity


class SpecialistFindingDraft(BaseModel):
    """Model-emitted finding draft before canonical tagging by the backend."""

    category: FindingCategory
    severity: FindingSeverity
    title: str = Field(..., min_length=1, max_length=300)
    evidence: str = Field(..., max_length=4_000)
    explanation: str = Field(..., max_length=4_000)
    recommendation: str = Field(..., max_length=4_000)
    confidence: float = Field(..., ge=0.0, le=1.0)

    def to_canonical(self, *, finding_id: str, forced_category: FindingCategory | None = None) -> Finding:
        """Convert to canonical Finding, enforcing honest AI tagging."""
        return Finding(
            id=finding_id,
            category=forced_category or self.category,
            severity=self.severity,
            title=self.title.strip(),
            evidence=self.evidence.strip(),
            explanation=self.explanation.strip(),
            recommendation=self.recommendation.strip(),
            source="ai",
            confidence=round(self.confidence, 3),
            verification_status="ai_suggested",
        )


class StatementAuditOutput(BaseModel):
    findings: list[SpecialistFindingDraft] = Field(default_factory=list, max_length=25)


class EditorialReviewOutput(BaseModel):
    findings: list[SpecialistFindingDraft] = Field(default_factory=list, max_length=25)


class DifficultyCalibrationOutput(BaseModel):
    estimated_rating_range: str = Field(..., min_length=1, max_length=60)
    band: Literal["beginner", "easy", "medium", "hard", "expert", "unknown"] = "unknown"
    confidence: float = Field(..., ge=0.0, le=1.0)
    prerequisite_tags: list[str] = Field(default_factory=list, max_length=15)
    rationale: str = Field(..., min_length=1, max_length=3_000)

    def to_canonical(self) -> DifficultyAssessment:
        cleaned_tags = [tag.strip() for tag in self.prerequisite_tags if tag.strip()]
        return DifficultyAssessment(
            estimated_rating_range=self.estimated_rating_range.strip(),
            band=self.band,
            confidence=round(self.confidence, 3),
            prerequisite_tags=cleaned_tags,
            rationale=self.rationale.strip(),
        )


class EdgeCaseDraft(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    input_example: str = Field(..., max_length=2_000)
    expected_issue: str = Field(..., max_length=1_000)

    def to_canonical(self) -> EdgeCase:
        return EdgeCase(
            title=self.title.strip(),
            input_example=self.input_example,
            expected_issue=self.expected_issue.strip(),
            source="ai",
        )


class EdgeCaseAnalysisOutput(BaseModel):
    edge_cases: list[EdgeCaseDraft] = Field(default_factory=list, max_length=20)
