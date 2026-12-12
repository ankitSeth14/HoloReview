"""HTTP-layer unit tests for GeminiProvider and OpenAIProvider via MockTransport (Owner: Arya)."""

import asyncio
import json

import httpx
import pytest

from app.ai.providers import GeminiProvider, OpenAIProvider
from app.ai.specialists.schemas import DifficultyCalibrationOutput
from app.core.exceptions import (
    AIProviderAuthError,
    AIProviderError,
    AIProviderRateLimitError,
    AIProviderResponseError,
)

_VALID_DIFFICULTY = {
    "estimated_rating_range": "900-1200",
    "band": "easy",
    "confidence": 0.72,
    "prerequisite_tags": ["dynamic programming", "prefix sums"],
    "rationale": "Kadane-style DP over contiguous subarrays.",
}


def test_gemini_provider_sends_header_auth_and_parses_response() -> None:
    captured: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["api_key_header"] = request.headers.get("x-goog-api-key")
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {
                        "finishReason": "STOP",
                        "content": {"parts": [{"text": json.dumps(_VALID_DIFFICULTY)}]},
                    }
                ]
            },
        )

    provider = GeminiProvider(
        api_key="AIzaFakeTestKeyForUnitTestsOnly123456",
        model="gemini-2.0-flash",
        max_retries=0,
        transport=httpx.MockTransport(handler),
    )
    result = asyncio.run(
        provider.generate_structured(
            system_prompt="sys",
            user_prompt="user",
            response_schema=DifficultyCalibrationOutput,
        )
    )
    assert result.band == "easy"
    assert captured["api_key_header"] == "AIzaFakeTestKeyForUnitTestsOnly123456"
    assert "AIzaFakeTestKeyForUnitTestsOnly123456" not in captured["url"]


def test_gemini_provider_handles_401_429_500_without_leaking_key() -> None:
    secret = "AIzaSecretLeakCheck987654321098765"

    for status, expected_exc in [
        (401, AIProviderAuthError),
        (403, AIProviderAuthError),
        (429, AIProviderRateLimitError),
        (500, AIProviderError),
    ]:
        transport = httpx.MockTransport(
            lambda _req, s=status: httpx.Response(s, text=f"bad key {secret}")
        )
        provider = GeminiProvider(api_key=secret, max_retries=0, transport=transport)
        with pytest.raises(expected_exc) as exc_info:
            asyncio.run(
                provider.generate_structured(
                    system_prompt="sys",
                    user_prompt="user",
                    response_schema=DifficultyCalibrationOutput,
                )
            )
        assert secret not in str(exc_info.value)


def test_gemini_provider_rejects_safety_blocked_and_oversized_responses() -> None:
    blocked_transport = httpx.MockTransport(
        lambda _req: httpx.Response(
            200,
            json={"candidates": [{"finishReason": "SAFETY", "content": {"parts": []}}]},
        )
    )
    provider = GeminiProvider(api_key="test-key", max_retries=0, transport=blocked_transport)
    with pytest.raises(AIProviderResponseError):
        asyncio.run(
            provider.generate_structured(
                system_prompt="sys",
                user_prompt="user",
                response_schema=DifficultyCalibrationOutput,
            )
        )

    huge_transport = httpx.MockTransport(
        lambda _req: httpx.Response(200, text="x" * 2048)
    )
    small_provider = GeminiProvider(
        api_key="test-key",
        max_response_bytes=512,
        max_retries=0,
        transport=huge_transport,
    )
    with pytest.raises(AIProviderResponseError):
        asyncio.run(
            small_provider.generate_structured(
                system_prompt="sys",
                user_prompt="user",
                response_schema=DifficultyCalibrationOutput,
            )
        )


def test_openai_provider_sends_bearer_auth_and_parses_response() -> None:
    captured: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["auth"] = request.headers.get("authorization")
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": json.dumps(_VALID_DIFFICULTY)},
                    }
                ]
            },
        )

    provider = OpenAIProvider(
        api_key="sk-test-fake-key-000000000000000",
        model="gpt-4o-mini",
        max_retries=0,
        transport=httpx.MockTransport(handler),
    )
    result = asyncio.run(
        provider.generate_structured(
            system_prompt="sys",
            user_prompt="user",
            response_schema=DifficultyCalibrationOutput,
        )
    )
    assert result.estimated_rating_range == "900-1200"
    assert captured["auth"] == "Bearer sk-test-fake-key-000000000000000"


def test_openai_provider_handles_401_429_and_content_filter() -> None:
    secret = "sk-secret-must-not-leak-999999999999"

    for status, expected_exc in [
        (401, AIProviderAuthError),
        (429, AIProviderRateLimitError),
    ]:
        transport = httpx.MockTransport(
            lambda _req, s=status: httpx.Response(s, text=f"error {secret}")
        )
        provider = OpenAIProvider(api_key=secret, max_retries=0, transport=transport)
        with pytest.raises(expected_exc) as exc_info:
            asyncio.run(
                provider.generate_structured(
                    system_prompt="sys",
                    user_prompt="user",
                    response_schema=DifficultyCalibrationOutput,
                )
            )
        assert secret not in str(exc_info.value)

    filtered_transport = httpx.MockTransport(
        lambda _req: httpx.Response(
            200,
            json={"choices": [{"finish_reason": "content_filter", "message": {"content": ""}}]},
        )
    )
    filtered_provider = OpenAIProvider(
        api_key=secret,
        max_retries=0,
        transport=filtered_transport,
    )
    with pytest.raises(AIProviderResponseError):
        asyncio.run(
            filtered_provider.generate_structured(
                system_prompt="sys",
                user_prompt="user",
                response_schema=DifficultyCalibrationOutput,
            )
        )


def test_openai_provider_network_error_redacts_secret() -> None:
    secret = "sk-network-secret-1111111111111111"

    def fail_connect(_req: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(f"failed connecting with {secret}")

    provider = OpenAIProvider(
        api_key=secret,
        max_retries=0,
        transport=httpx.MockTransport(fail_connect),
    )
    with pytest.raises(AIProviderError) as exc_info:
        asyncio.run(
            provider.generate_structured(
                system_prompt="sys",
                user_prompt="user",
                response_schema=DifficultyCalibrationOutput,
            )
        )
    assert secret not in str(exc_info.value)
