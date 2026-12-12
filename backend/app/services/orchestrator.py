"""Audit Orchestrator interface stub (Owner: Arya).

Connects Ankit's `run_static_checks(problem)` with Arya's `AIReviewCoordinator`.
"""

from uuid import uuid4

from app.ai.coordinator import AIReviewCoordinator
from app.analysis.runner import run_static_checks
from app.schemas.audit import AuditResponse, AuditSummary, VerificationMetadata
from app.schemas.problem import AuditRequest


class AuditOrchestrator:
    """Runs static and AI engines, aggregates results, and enforces fault isolation."""

    def __init__(self, ai_coordinator: AIReviewCoordinator | None = None) -> None:
        self.ai_coordinator = ai_coordinator or AIReviewCoordinator()

    async def run_audit(self, request: AuditRequest) -> AuditResponse:
        static_result = run_static_checks(request)
        ai_result = await self.ai_coordinator.run(request)

        return AuditResponse(
            audit_id=f"aud_{uuid4().hex[:8]}",
            status="partial",
            difficulty=ai_result.difficulty,
            summary=AuditSummary(
                overall_verdict="Scaffold Ready",
                overview="Architecture scaffolded. Implement Module A and Module B to populate findings.",
                total_findings=0,
                counts_by_severity={},
                counts_by_source={"static": 0, "ai": 0},
            ),
            findings=[],
            edge_cases=ai_result.edge_cases,
            complexity_assessment=static_result.complexity_assessment,
            recommendations=[],
            verification_metadata=VerificationMetadata(
                static_engine_status=static_result.status,
                ai_engine_status=ai_result.status,
                specialist_statuses=ai_result.specialist_statuses,
                warnings=[*static_result.warnings, *ai_result.warnings],
            ),
        )
