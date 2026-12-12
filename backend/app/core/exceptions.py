"""Typed exception hierarchy for HOLOREVIEW backend (Owner: Arya)."""

from typing import Any


class HoloreviewError(Exception):
    """Base exception mapped to the canonical ErrorResponse envelope."""

    def __init__(
        self,
        message: str,
        *,
        error_code: str = "INTERNAL_ERROR",
        status_code: int = 500,
        details: list[dict[str, Any]] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        self.details = details or []


class BadRequestError(HoloreviewError):
    def __init__(self, message: str, details: list[dict[str, Any]] | None = None) -> None:
        super().__init__(
            message,
            error_code="BAD_REQUEST",
            status_code=400,
            details=details,
        )


class AuditNotFoundError(HoloreviewError):
    def __init__(self, audit_id: str) -> None:
        super().__init__(
            f"Audit '{audit_id}' was not found.",
            error_code="AUDIT_NOT_FOUND",
            status_code=404,
            details=[{"field": "audit_id", "issue": f"No stored audit matches '{audit_id}'."}],
        )


class PayloadTooLargeError(HoloreviewError):
    def __init__(self, max_bytes: int) -> None:
        super().__init__(
            f"Request payload exceeds the maximum allowed size of {max_bytes} bytes.",
            error_code="PAYLOAD_TOO_LARGE",
            status_code=413,
            details=[{"field": None, "issue": f"Payload must not exceed {max_bytes} bytes."}],
        )


class AIProviderError(HoloreviewError):
    """Base error for failures originating from an LLM provider."""

    def __init__(self, message: str, *, error_code: str = "AI_PROVIDER_ERROR") -> None:
        super().__init__(message, error_code=error_code, status_code=502)


class AIProviderNotConfiguredError(AIProviderError):
    """Raised when a live LLM provider is selected without required credentials or valid name."""

    def __init__(self, message: str) -> None:
        super().__init__(message, error_code="AI_PROVIDER_NOT_CONFIGURED")


class AIProviderTimeoutError(AIProviderError):
    """Raised when an LLM provider call exceeds the configured timeout."""

    def __init__(self, message: str) -> None:
        super().__init__(message, error_code="AI_PROVIDER_TIMEOUT")


class AIProviderResponseError(AIProviderError):
    """Raised when an LLM provider returns malformed, oversized, or schema-invalid output."""

    def __init__(self, message: str) -> None:
        super().__init__(message, error_code="AI_PROVIDER_INVALID_RESPONSE")


class AIProviderAuthError(AIProviderError):
    """Raised when an LLM provider rejects configured credentials (HTTP 401/403)."""

    def __init__(self, message: str) -> None:
        super().__init__(message, error_code="AI_PROVIDER_AUTH_ERROR")


class AIProviderRateLimitError(AIProviderError):
    """Raised when an LLM provider rate-limits a request (HTTP 429)."""

    def __init__(self, message: str) -> None:
        super().__init__(message, error_code="AI_PROVIDER_RATE_LIMIT")
