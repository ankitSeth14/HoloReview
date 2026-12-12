"""FastAPI routes matching docs/api/API_CONTRACT.md (Owner: Arya)."""

from fastapi import APIRouter, Depends, Request

from app.core.config import settings
from app.core.exceptions import AuditNotFoundError
from app.schemas.audit import AuditResponse, ErrorResponse, HealthResponse
from app.schemas.problem import AuditRequest
from app.services.orchestrator import AuditOrchestrator

router = APIRouter(prefix="/api", tags=["audit"])


def get_orchestrator(request: Request) -> AuditOrchestrator:
    orchestrator = getattr(request.app.state, "orchestrator", None)
    if orchestrator is None:
        orchestrator = AuditOrchestrator()
        request.app.state.orchestrator = orchestrator
    return orchestrator


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(
        ai_provider_configured=settings.ai_provider_configured,
        ai_provider=settings.normalized_llm_provider,
    )


@router.post(
    "/audit",
    response_model=AuditResponse,
    responses={
        400: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
        502: {"model": ErrorResponse},
    },
)
async def create_audit(
    payload: AuditRequest,
    orchestrator: AuditOrchestrator = Depends(get_orchestrator),
) -> AuditResponse:
    return await orchestrator.run_audit(payload)


@router.get(
    "/audit/{audit_id}",
    response_model=AuditResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
async def get_audit(
    audit_id: str,
    orchestrator: AuditOrchestrator = Depends(get_orchestrator),
) -> AuditResponse:
    audit = orchestrator.get_audit(audit_id)
    if audit is None:
        raise AuditNotFoundError(audit_id)
    return audit
