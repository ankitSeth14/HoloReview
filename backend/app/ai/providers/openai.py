"""OpenAI & OpenAI-compatible Chat Completions provider adapter using httpx (Owner: Arya)."""

import json
import logging
from typing import Any

import httpx

from app.ai.providers.base import LLMProvider
from app.ai.providers.gemini import _read_bounded_bytes
from app.core.exceptions import (
    AIProviderAuthError,
    AIProviderError,
    AIProviderNotConfiguredError,
    AIProviderRateLimitError,
    AIProviderResponseError,
    AIProviderTimeoutError,
)
from app.core.logging import redact_secrets

logger = logging.getLogger("holoreview.ai.providers.openai")

_DEFAULT_OPENAI_BASE_URL = "https://api.openai.com/v1"


class OpenAIProvider(LLMProvider):
    """Calls OpenAI (or compatible) /chat/completions endpoint in JSON mode."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str = "gpt-4o-mini",
        base_url: str = "",
        timeout_seconds: float = 30.0,
        max_response_bytes: int = 131_072,
        max_retries: int = 1,
        temperature: float = 0.1,
        provider_label: str = "openai",
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        super().__init__(
            model=model,
            timeout_seconds=timeout_seconds,
            max_response_bytes=max_response_bytes,
            max_retries=max_retries,
            temperature=temperature,
        )
        self._api_key = api_key.strip()
        self._base_url = (base_url.strip() or _DEFAULT_OPENAI_BASE_URL).rstrip("/")
        self._provider_label = provider_label
        self._transport = transport

    @property
    def provider_name(self) -> str:
        return self._provider_label

    @property
    def is_configured(self) -> bool:
        return bool(self._api_key)

    async def _complete_json(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        schema_name: str,
        schema_json: dict[str, Any],
    ) -> str:
        if not self._api_key:
            raise AIProviderNotConfiguredError(
                f"Provider '{self._provider_label}' is selected, but LLM_API_KEY is not configured."
            )

        url = f"{self._base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self._api_key}",
        }
        body: dict[str, Any] = {
            "model": self.model,
            "temperature": self.temperature,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout_seconds,
                transport=self._transport,
            ) as client:
                async with client.stream("POST", url, headers=headers, json=body) as response:
                    status_code = response.status_code
                    if status_code >= 400:
                        raw_err = await _read_bounded_bytes(response, 4096, self._provider_label)
                        safe_body = redact_secrets(
                            raw_err.decode("utf-8", errors="replace")[:300],
                            (self._api_key,),
                        )
                        logger.warning(
                            "%s HTTP %d for %s: %s",
                            self._provider_label,
                            status_code,
                            schema_name,
                            safe_body,
                        )
                        if status_code in {401, 403}:
                            raise AIProviderAuthError(
                                f"{self._provider_label} API authentication failed (HTTP {status_code})."
                            )
                        if status_code == 429:
                            raise AIProviderRateLimitError(
                                f"{self._provider_label} API rate limit exceeded (HTTP 429)."
                            )
                        raise AIProviderError(
                            f"{self._provider_label} API returned HTTP {status_code}."
                        )

                    raw_bytes = await _read_bounded_bytes(
                        response,
                        self.max_response_bytes,
                        self._provider_label,
                    )
        except httpx.TimeoutException as exc:
            raise AIProviderTimeoutError(
                f"{self._provider_label} request timed out after {self.timeout_seconds}s."
            ) from exc
        except httpx.RequestError as exc:
            safe_detail = redact_secrets(str(exc), (self._api_key,))
            logger.warning(
                "%s network error for %s: %s",
                self._provider_label,
                schema_name,
                safe_detail,
            )
            raise AIProviderError(f"Unable to reach {self._provider_label} API.") from exc

        try:
            data = json.loads(raw_bytes.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise AIProviderResponseError(
                f"{self._provider_label} returned non-JSON HTTP body."
            ) from exc

        choices = data.get("choices")
        if not isinstance(choices, list) or not choices:
            raise AIProviderResponseError(f"{self._provider_label} response contained no choices.")

        first = choices[0]
        if not isinstance(first, dict):
            raise AIProviderResponseError(f"{self._provider_label} choice entry was not an object.")

        finish_reason = str(first.get("finish_reason", "")).lower()
        if finish_reason == "content_filter":
            raise AIProviderResponseError(
                f"{self._provider_label} blocked the response (finish_reason=content_filter)."
            )

        content = first.get("message", {}).get("content", "")
        if not isinstance(content, str) or not content.strip():
            raise AIProviderResponseError(
                f"{self._provider_label} response message contained no text."
            )
        return content.strip()
