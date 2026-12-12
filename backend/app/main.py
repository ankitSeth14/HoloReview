"""HOLOREVIEW FastAPI application entry point (Owner: Arya)."""

import logging
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.routes import router as audit_router
from app.core.config import settings
from app.core.exceptions import HoloreviewError
from app.core.logging import configure_logging, redact_secrets, request_id_var
from app.schemas.audit import ErrorDetail, ErrorResponse
from app.services.orchestrator import AuditOrchestrator

logger = logging.getLogger("holoreview.api")


def _build_error_response(
    *,
    status_code: int,
    error_code: str,
    message: str,
    request_id: str,
    details: list[ErrorDetail] | None = None,
) -> JSONResponse:
    payload = ErrorResponse(
        error_code=error_code,
        message=redact_secrets(message, (settings.llm_api_key,)),
        details=details or [],
        request_id=request_id,
    )
    return JSONResponse(status_code=status_code, content=payload.model_dump())


def create_app(orchestrator: AuditOrchestrator | None = None) -> FastAPI:
    configure_logging(level=settings.log_level, secrets=(settings.llm_api_key,))

    application = FastAPI(
        title="HOLOREVIEW API",
        description="AI-powered Competitive Programming Problem Design, Difficulty Calibration & Editorial Auditor",
        version="0.1.0",
    )
    application.state.orchestrator = orchestrator or AuditOrchestrator()

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    @application.middleware("http")
    async def request_context_and_size_guard(request: Request, call_next):
        req_id = f"req_{uuid4().hex[:8]}"
        request.state.request_id = req_id
        token = request_id_var.set(req_id)
        try:
            if request.method in {"POST", "PUT", "PATCH"}:
                content_length = request.headers.get("content-length")
                if content_length is not None:
                    try:
                        if int(content_length) > settings.max_request_size_bytes:
                            return _build_error_response(
                                status_code=413,
                                error_code="PAYLOAD_TOO_LARGE",
                                message=(
                                    f"Request payload exceeds the maximum allowed size of "
                                    f"{settings.max_request_size_bytes} bytes."
                                ),
                                request_id=req_id,
                            )
                    except ValueError:
                        return _build_error_response(
                            status_code=400,
                            error_code="BAD_REQUEST",
                            message="Invalid Content-Length header.",
                            request_id=req_id,
                        )
                else:
                    # Guard chunked or Content-Length-less requests against unbounded buffering.
                    body_chunks: list[bytes] = []
                    total_bytes = 0
                    while True:
                        message = await request.receive()
                        if message["type"] != "http.request":
                            break
                        chunk = message.get("body", b"")
                        total_bytes += len(chunk)
                        if total_bytes > settings.max_request_size_bytes:
                            return _build_error_response(
                                status_code=413,
                                error_code="PAYLOAD_TOO_LARGE",
                                message=(
                                    f"Request payload exceeds the maximum allowed size of "
                                    f"{settings.max_request_size_bytes} bytes."
                                ),
                                request_id=req_id,
                            )
                        body_chunks.append(chunk)
                        if not message.get("more_body", False):
                            break
                    buffered_body = b"".join(body_chunks)
                    sent = False

                    async def replay_receive():
                        nonlocal sent
                        if not sent:
                            sent = True
                            return {"type": "http.request", "body": buffered_body, "more_body": False}
                        return {"type": "http.disconnect"}

                    request._receive = replay_receive

            response = await call_next(request)
            response.headers["X-Request-ID"] = req_id
            return response
        finally:
            request_id_var.reset(token)

    @application.exception_handler(HoloreviewError)
    async def handle_holoreview_error(request: Request, exc: HoloreviewError) -> JSONResponse:
        req_id = getattr(request.state, "request_id", f"req_{uuid4().hex[:8]}")
        details = [
            ErrorDetail(field=item.get("field"), issue=str(item.get("issue", "")))
            for item in exc.details
        ]
        return _build_error_response(
            status_code=exc.status_code,
            error_code=exc.error_code,
            message=exc.message,
            request_id=req_id,
            details=details,
        )

    @application.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        req_id = getattr(request.state, "request_id", f"req_{uuid4().hex[:8]}")
        details = []
        for err in exc.errors():
            loc = [str(part) for part in err.get("loc", ()) if part != "body"]
            field = ".".join(loc) if loc else None
            details.append(ErrorDetail(field=field, issue=str(err.get("msg", "Invalid value."))))
        return _build_error_response(
            status_code=422,
            error_code="VALIDATION_ERROR",
            message="Request payload failed validation.",
            request_id=req_id,
            details=details,
        )

    @application.exception_handler(StarletteHTTPException)
    async def handle_http_exception(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        req_id = getattr(request.state, "request_id", f"req_{uuid4().hex[:8]}")
        code_map = {
            400: "BAD_REQUEST",
            404: "NOT_FOUND",
            413: "PAYLOAD_TOO_LARGE",
            422: "VALIDATION_ERROR",
        }
        return _build_error_response(
            status_code=exc.status_code,
            error_code=code_map.get(exc.status_code, "HTTP_ERROR"),
            message=str(exc.detail),
            request_id=req_id,
        )

    @application.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        req_id = getattr(request.state, "request_id", f"req_{uuid4().hex[:8]}")
        logger.error("Unhandled server exception (%s)", type(exc).__name__)
        return _build_error_response(
            status_code=500,
            error_code="INTERNAL_ERROR",
            message="An unexpected internal server error occurred.",
            request_id=req_id,
        )

    application.include_router(audit_router)
    return application


app = create_app()
