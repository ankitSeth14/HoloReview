"""Automated tests for the LLM provider abstraction and safety helpers (Owner: Arya)."""

import asyncio
import json

import pytest

from app.ai.providers import LLMProvider, MockLLMProvider, create_llm_provider
from app.ai.providers.json_utils import validate_structured_response
from app.ai.specialists.schemas import DifficultyCalibrationOutput, StatementAuditOutput
from app.core.config import Settings
from app.core.exceptions import (
    AIProviderError,
    AIProviderNotConfiguredError,
    AIProviderResponseError,
    AIProviderTimeoutError,
)
from app.core.logging import redact_secrets


class _SequenceProvider(LLMProvider):
    def __init__(self, responses: list[str], *, delay: float = 0.0, timeout_seconds: float = 5.0):
        super().__init__(model="seq-test", timeout_seconds=timeout_seconds, max_retries=1)
        self._responses = list(responses)
        self._delay = delay
        self.calls = 0

    @property
    def provider_name(self) -> str:
        return "sequence"

    async def _complete_json(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        schema_name: str,
        schema_json: dict,
    ) -> str:
        self.calls += 1
        if self._delay:
            await asyncio.sleep(self._delay)
        if not self._responses:
            raise AIProviderError("No more canned responses.")
        return self._responses.pop(0)


def test_factory_creates_mock_provider() -> None:
    provider = create_llm_provider(Settings(llm_provider="mock"))
    assert isinstance(provider, MockLLMProvider)
    assert provider.is_configured is True


def test_factory_rejects_missing_api_key_for_live_providers() -> None:
    for name in ("gemini", "openai", "openai_compatible"):
        with pytest.raises(AIProviderNotConfiguredError):
            create_llm_provider(Settings(llm_provider=name, llm_api_key=""))


def test_factory_rejects_unknown_provider() -> None:
    with pytest.raises(AIProviderNotConfiguredError):
        create_llm_provider(Settings(llm_provider="unknown_llm", llm_api_key="abc123"))


def test_validate_structured_response_rejects_invalid_json() -> None:
    with pytest.raises(AIProviderResponseError):
        validate_structured_response("not json at all", StatementAuditOutput)


def test_validate_structured_response_rejects_missing_required_fields() -> None:
    with pytest.raises(AIProviderResponseError):
        validate_structured_response(
            json.dumps({"band": "easy"}),
            DifficultyCalibrationOutput,
        )


def test_validate_structured_response_rejects_oversized_payload() -> None:
    huge = json.dumps({"findings": [], "pad": "x" * 2048})
    with pytest.raises(AIProviderResponseError):
        validate_structured_response(huge, StatementAuditOutput, max_bytes=256)


def test_provider_retries_once_on_malformed_json_and_succeeds() -> None:
    valid_payload = json.dumps(
        {
            "estimated_rating_range": "900-1100",
            "band": "easy",
            "confidence": 0.7,
            "prerequisite_tags": ["greedy"],
            "rationale": "Simple tracking of min and max elements.",
        }
    )
    provider = _SequenceProvider(["{invalid json", valid_payload])
    result = asyncio.run(
        provider.generate_structured(
            system_prompt="sys",
            user_prompt="user",
            response_schema=DifficultyCalibrationOutput,
        )
    )
    assert provider.calls == 2
    assert result.band == "easy"


def test_provider_timeout_raises_timeout_error() -> None:
    provider = _SequenceProvider(["{}"], delay=0.2, timeout_seconds=0.02)
    with pytest.raises(AIProviderTimeoutError):
        asyncio.run(
            provider.generate_structured(
                system_prompt="sys",
                user_prompt="user",
                response_schema=StatementAuditOutput,
            )
        )


def test_secret_redaction_scrubs_credentials() -> None:
    raw = "Authorization: Bearer super_secret_token_12345 ?key=abcDEF123456 mykey=AIzaSy123456789012345678901234"
    scrubbed = redact_secrets(raw, ("super_secret_token_12345",))
    assert "super_secret_token_12345" not in scrubbed
    assert "abcDEF123456" not in scrubbed
    assert "AIzaSy123456789012345678901234" not in scrubbed
    assert "[REDACTED]" in scrubbed


def test_validate_structured_response_rejects_nan_and_infinity() -> None:
    with pytest.raises(AIProviderResponseError):
        validate_structured_response(
            '{"estimated_rating_range": "800-1000", "band": "easy", "confidence": NaN, "prerequisite_tags": [], "rationale": "x"}',
            DifficultyCalibrationOutput,
        )


def test_generate_structured_checks_is_configured() -> None:
    class _UnconfiguredProvider(_SequenceProvider):
        @property
        def is_configured(self) -> bool:
            return False

    provider = _UnconfiguredProvider(["{}"])
    with pytest.raises(AIProviderNotConfiguredError):
        asyncio.run(
            provider.generate_structured(
                system_prompt="sys",
                user_prompt="user",
                response_schema=StatementAuditOutput,
            )
        )
    assert provider.calls == 0
