"""Provider-independent LLM abstraction (Owner: Arya)."""

import asyncio
import json
import logging
from abc import ABC, abstractmethod
from typing import TypeVar

from pydantic import BaseModel

from app.ai.providers.json_utils import validate_structured_response
from app.core.exceptions import (
    AIProviderError,
    AIProviderNotConfiguredError,
    AIProviderResponseError,
    AIProviderTimeoutError,
)

logger = logging.getLogger("holoreview.ai.providers")

T = TypeVar("T", bound=BaseModel)


class LLMProvider(ABC):
    """Abstract interface for structured-output LLM providers."""

    def __init__(
        self,
        *,
        model: str,
        timeout_seconds: float = 30.0,
        max_response_bytes: int = 131_072,
        max_retries: int = 1,
        temperature: float = 0.1,
    ) -> None:
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.max_response_bytes = max_response_bytes
        self.max_retries = max_retries
        self.temperature = temperature

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Short identifier for this provider (e.g. 'mock', 'gemini', 'openai')."""

    @property
    def is_configured(self) -> bool:
        """Whether this provider has the credentials/settings required to run."""
        return True

    @abstractmethod
    async def _complete_json(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        schema_name: str,
        schema_json: dict,
    ) -> str:
        """Submit a structured JSON request to the underlying provider and return raw text."""

    async def generate_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[T],
        schema_name: str | None = None,
        max_retries: int | None = None,
    ) -> T:
        """Request JSON matching `response_schema`, enforce timeout, and validate strictly.

        Retries up to `max_retries` times ONLY for malformed or schema-invalid outputs,
        not for missing credentials, timeouts, or provider outages.
        """
        if not self.is_configured:
            raise AIProviderNotConfiguredError(
                f"LLM provider '{self.provider_name}' is not configured."
            )

        retries = self.max_retries if max_retries is None else max_retries
        name = schema_name or response_schema.__name__
        schema_json = response_schema.model_json_schema()
        current_prompt = user_prompt
        last_error: AIProviderResponseError | None = None

        for attempt in range(retries + 1):
            try:
                raw_text = await asyncio.wait_for(
                    self._complete_json(
                        system_prompt=system_prompt,
                        user_prompt=current_prompt,
                        schema_name=name,
                        schema_json=schema_json,
                    ),
                    timeout=self.timeout_seconds,
                )
            except asyncio.TimeoutError as exc:
                raise AIProviderTimeoutError(
                    f"LLM provider '{self.provider_name}' timed out after {self.timeout_seconds}s."
                ) from exc
            except AIProviderError:
                raise
            except Exception as exc:
                logger.warning(
                    "Unexpected provider error from '%s': %s",
                    self.provider_name,
                    type(exc).__name__,
                )
                raise AIProviderError(
                    f"LLM provider '{self.provider_name}' request failed ({type(exc).__name__})."
                ) from exc

            try:
                return validate_structured_response(
                    raw_text,
                    response_schema,
                    max_bytes=self.max_response_bytes,
                )
            except AIProviderResponseError as exc:
                last_error = exc
                logger.warning(
                    "Invalid structured output for %s (attempt %d/%d): %s",
                    name,
                    attempt + 1,
                    retries + 1,
                    exc.message,
                )
                if attempt < retries:
                    current_prompt = (
                        f"{user_prompt}\n\n"
                        f"[SCHEMA REMINDER]\n"
                        f"Your previous response was invalid ({exc.message}). "
                        f"Respond ONLY with a single valid JSON object matching this JSON Schema:\n"
                        f"{json.dumps(schema_json, ensure_ascii=True)}"
                    )

        assert last_error is not None
        raise last_error
