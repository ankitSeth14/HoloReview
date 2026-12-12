"""Google Gemini REST API provider adapter using httpx (Owner: Arya)."""

import logging
from typing import Any

import httpx

from app.ai.providers.base import LLMProvider
from app.core.exceptions import (
    AIProviderError,
    AIProviderNotConfiguredError,
    AIProviderResponseError,
    AIProviderTimeoutError,
)
from app.core.logging import redact_secrets

logger = logging.getLogger("holoreview.ai.providers.gemini")

_DEFAULT_GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"


class GeminiProvider(LLMProvider):
    """Calls Gemini generateContent over HTTPS with header-based authentication."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str = "gemini-2.0-flash",
        base_url: str = "",
        timeout_seconds: float = 30.0,
        max_response_bytes: int = 131_072,
        max_retries: int = 1,
        temperature: float = 0.1,
    ) -> None:
        super().__init__(
            model=model,
            timeout_seconds=timeout_seconds,
            max_response_bytes=max_response_bytes,
            max_retries=max_retries,
            temperature=temperature,
        )
        self._api_key = api_key.strip()
        self._base_url = (base_url.strip() or _DEFAULT_GEMINI_BASE_URL).rstrip("/")

    @property
    def provider_name(self) -> str:
        return "gemini"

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
                "Gemini provider is selected, but LLM_API_KEY is not configured."
            )

        url = f"{self._base_url}/models/{self.model}:generateContent"
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self._api_key,
        }
        body: dict[str, Any] = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {
                "temperature": self.temperature,
                "responseMimeType": "application/json",
            },
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
                response = await client.post(url, headers=headers, json=body)
        except httpx.TimeoutException as exc:
            raise AIProviderTimeoutError(
                f"Gemini request timed out after {self.timeout_seconds}s."
            ) from exc
        except httpx.RequestError as exc:
            safe_detail = redact_secrets(str(exc), (self._api_key,))
            logger.warning("Gemini network error for %s: %s", schema_name, safe_detail)
            raise AIProviderError("Unable to reach Gemini API.") from exc

        if response.status_code >= 400:
            safe_body = redact_secrets(response.text[:300], (self._api_key,))
            logger.warning("Gemini HTTP %d for %s: %s", response.status_code, schema_name, safe_body)
            raise AIProviderError(f"Gemini API returned HTTP {response.status_code}.")

        if len(response.content) > self.max_response_bytes:
            raise AIProviderResponseError(
                f"Gemini HTTP response exceeded {self.max_response_bytes} bytes."
            )

        try:
            data = response.json()
        except ValueError as exc:
            raise AIProviderResponseError("Gemini returned non-JSON HTTP body.") from exc

        candidates = data.get("candidates")
        if not isinstance(candidates, list) or not candidates:
            raise AIProviderResponseError("Gemini response contained no candidates.")

        parts = candidates[0].get("content", {}).get("parts", [])
        text_chunks = [part.get("text", "") for part in parts if isinstance(part, dict)]
        combined = "".join(text_chunks).strip()
        if not combined:
            raise AIProviderResponseError("Gemini response candidate contained no text.")
        return combined
