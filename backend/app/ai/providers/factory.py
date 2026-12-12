"""Factory for constructing configured LLMProvider instances (Owner: Arya)."""

from app.ai.providers.base import LLMProvider
from app.ai.providers.gemini import GeminiProvider
from app.ai.providers.mock import MockLLMProvider
from app.ai.providers.openai import OpenAIProvider
from app.core.config import Settings, settings as default_settings
from app.core.exceptions import AIProviderNotConfiguredError


def create_llm_provider(config: Settings | None = None) -> LLMProvider:
    """Create the LLMProvider selected by environment configuration."""
    cfg = config or default_settings
    provider_name = cfg.normalized_llm_provider

    if provider_name == "mock":
        return MockLLMProvider(
            timeout_seconds=cfg.llm_timeout_seconds,
            max_response_bytes=cfg.llm_max_response_bytes,
            max_retries=cfg.llm_max_retries,
            temperature=cfg.llm_temperature,
        )

    if provider_name == "gemini":
        if not cfg.llm_api_key.strip():
            raise AIProviderNotConfiguredError(
                "LLM_PROVIDER is set to 'gemini', but LLM_API_KEY is not configured."
            )
        return GeminiProvider(
            api_key=cfg.llm_api_key,
            model=cfg.llm_model,
            base_url=cfg.llm_base_url,
            timeout_seconds=cfg.llm_timeout_seconds,
            max_response_bytes=cfg.llm_max_response_bytes,
            max_retries=cfg.llm_max_retries,
            temperature=cfg.llm_temperature,
        )

    if provider_name in {"openai", "openai_compatible"}:
        if not cfg.llm_api_key.strip():
            raise AIProviderNotConfiguredError(
                f"LLM_PROVIDER is set to '{provider_name}', but LLM_API_KEY is not configured."
            )
        return OpenAIProvider(
            api_key=cfg.llm_api_key,
            model=cfg.llm_model,
            base_url=cfg.llm_base_url,
            timeout_seconds=cfg.llm_timeout_seconds,
            max_response_bytes=cfg.llm_max_response_bytes,
            max_retries=cfg.llm_max_retries,
            temperature=cfg.llm_temperature,
            provider_label=provider_name,
        )

    raise AIProviderNotConfiguredError(
        f"Unsupported LLM_PROVIDER '{cfg.llm_provider}'. "
        "Supported values: 'mock', 'gemini', 'openai', 'openai_compatible'."
    )
