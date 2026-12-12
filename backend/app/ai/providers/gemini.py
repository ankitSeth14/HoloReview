"""Google Gemini REST API provider adapter using httpx (Owner: Arya)."""

import json
import logging
from typing import Any

import httpx

from app.ai.providers.base import LLMProvider
from app.core.exceptions import (
    AIProviderAuthError,
    AIProviderError,
    AIProviderNotConfiguredError,
    AIProviderRateLimitError,
    AIProviderResponseError,
    AIProviderTimeoutError,
)
from app.core.logging import redact_secrets

logger = logging.getLogger("holoreview.ai.providers.gemini")

_DEFAULT_GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"


async def _read_bounded_bytes(response: httpx.Response, max_bytes: int, provider_label: str) -> bytes:
    """Read an HTTP response body while enforcing an upper byte limit."""
    content_length = response.headers.get("content-length")
    if content_length is not None:
        try:
            if int(content_length) > max_bytes:
                raise AIProviderResponseError(
                    f"{provider_label} HTTP response exceeded {max_bytes} bytes."
                )
        except ValueError:
            pass

    chunks: list[bytes] = []
    total = 0
    async for chunk in response.aiter_bytes():
        total += len(chunk)
        if total > max_bytes:
            raise AIProviderResponseError(
                f"{provider_label} HTTP response exceeded {max_bytes} bytes."
            )
        chunks.append(chunk)
    return b"".join(chunks)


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
        self._base_url = (base_url.strip() or _DEFAULT_GEMINI_BASE_URL).rstrip("/")
        self._transport = transport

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
            async with httpx.AsyncClient(
                timeout=self.timeout_seconds,
                transport=self._transport,
            ) as client:
                async with client.stream("POST", url, headers=headers, json=body) as response:
                    status_code = response.status_code
                    if status_code >= 400:
                        raw_err = await _read_bounded_bytes(response, 4096, "Gemini")
                        safe_body = redact_secrets(
                            raw_err.decode("utf-8", errors="replace")[:300],
                            (self._api_key,),
                        )
                        logger.warning(
                            "Gemini HTTP %d for %s: %s",
                            status_code,
                            schema_name,
                            safe_body,
                        )
                        if status_code in {401, 403}:
                            raise AIProviderAuthError(
                                f"Gemini API authentication failed (HTTP {status_code})."
                            )
                        if status_code == 429:
                            raise AIProviderRateLimitError(
                                "Gemini API rate limit exceeded (HTTP 429)."
                            )
                        raise AIProviderError(f"Gemini API returned HTTP {status_code}.")

                    raw_bytes = await _read_bounded_bytes(response, self.max_response_bytes, "Gemini")
        except httpx.TimeoutException as exc:
            raise AIProviderTimeoutError(
                f"Gemini request timed out after {self.timeout_seconds}s."
            ) from exc
        except httpx.RequestError as exc:
            safe_detail = redact_secrets(str(exc), (self._api_key,))
            logger.warning("Gemini network error for %s: %s", schema_name, safe_detail)
            raise AIProviderError("Unable to reach Gemini API.") from exc

        try:
            data = json.loads(raw_bytes.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise AIProviderResponseError("Gemini returned non-JSON HTTP body.") from exc

        candidates = data.get("candidates")
        if not isinstance(candidates, list) or not candidates:
            raise AIProviderResponseError("Gemini response contained no candidates.")

        first = candidates[0]
        if not isinstance(first, dict):
            raise AIProviderResponseError("Gemini response candidate was not an object.")

        finish_reason = str(first.get("finishReason", "")).upper()
        if finish_reason in {"SAFETY", "RECITATION", "BLOCKLIST", "PROHIBITED_CONTENT"}:
            raise AIProviderResponseError(
                f"Gemini blocked the response (finishReason={finish_reason})."
            )

        parts = first.get("content", {}).get("parts", [])
        text_chunks = [part.get("text", "") for part in parts if isinstance(part, dict)]
        combined = "".join(text_chunks).strip()
        if not combined:
            raise AIProviderResponseError("Gemini response candidate contained no text.")
        return combined
