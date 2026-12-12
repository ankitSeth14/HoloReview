"""Structured logging with secret redaction (Owner: Arya)."""

import logging
import re
from contextvars import ContextVar

request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

_SECRET_PATTERNS = [
    re.compile(r"(Bearer\s+)[A-Za-z0-9._\-+/=]+", re.IGNORECASE),
    re.compile(r"([?&]key=)[A-Za-z0-9._\-]+", re.IGNORECASE),
    re.compile(r"(x-goog-api-key[\"']?\s*[:=]\s*[\"']?)[A-Za-z0-9._\-]+", re.IGNORECASE),
    re.compile(r"(api[_-]?key[\"']?\s*[:=]\s*[\"']?)[A-Za-z0-9._\-]+", re.IGNORECASE),
    re.compile(r"(sk-[A-Za-z0-9]{16,})"),
    re.compile(r"(AIza[0-9A-Za-z_\-]{20,})"),
]


def redact_secrets(text: str, extra_secrets: tuple[str, ...] = ()) -> str:
    """Redact credential-like tokens and explicit secret strings from text."""
    sanitized = text
    for secret in extra_secrets:
        if secret and len(secret) >= 6:
            sanitized = sanitized.replace(secret, "[REDACTED]")
    for pattern in _SECRET_PATTERNS:
        if pattern.groups == 2:
            sanitized = pattern.sub(r"\1[REDACTED]", sanitized)
        else:
            sanitized = pattern.sub("[REDACTED]", sanitized)
    return sanitized


class SecretRedactingFilter(logging.Filter):
    """Logging filter that injects request_id and scrubs secret patterns."""

    def __init__(self, secrets: tuple[str, ...] = ()) -> None:
        super().__init__()
        self._secrets = secrets

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_var.get("-")
        message = record.getMessage()
        redacted = redact_secrets(message, self._secrets)
        if redacted != message:
            record.msg = redacted
            record.args = ()
        return True


def configure_logging(level: str = "INFO", secrets: tuple[str, ...] = ()) -> None:
    """Configure root logger safely with request_id and secret redaction."""
    root = logging.getLogger("holoreview")
    root.setLevel(level.upper())

    if not root.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            fmt="%(asctime)s %(levelname)s [%(request_id)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%SZ",
        )
        handler.setFormatter(formatter)
        root.addHandler(handler)

    redacting_filter = SecretRedactingFilter(secrets=secrets)
    for handler in root.handlers:
        handler.filters = [f for f in handler.filters if not isinstance(f, SecretRedactingFilter)]
        handler.addFilter(redacting_filter)
