"""FastAPI route stubs matching docs/api/API_CONTRACT.md (Owner: Arya)."""

from fastapi import APIRouter

from app.core.config import settings
from app.schemas.audit import AuditResponse, HealthResponse
from app.schemas.problem import AuditRequest
from app.services.orchestrator import AuditOrchestrator

router = APIRouter(prefix="/api", tags=["audit"])
_orchestrator = AuditOrchestrator()


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(
        ai_provider_configured=settings.ai_provider_configured,
        ai_provider=settings.llm_provider,
    )


@router.post("/audit", response_model=AuditResponse)
async def create_audit(request: AuditRequest) -> AuditResponse:
    return await _orchestrator.run_audit(request)


@router.get("/audit/{audit_id}", response_model=AuditResponse)
async def get_audit(audit_id: str) -> AuditResponse:
    # TODO (Arya): Wire AuditStore lookup and return HTTP 404 ErrorResponse when missing.
    raise NotImplementedError(f"AuditStore lookup for {audit_id} not yet implemented.")
