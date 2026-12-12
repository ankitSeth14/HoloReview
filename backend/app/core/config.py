"""Environment-based application configuration (Owner: Arya)."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    log_level: str = "INFO"
    allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    max_request_size_bytes: int = Field(default=262_144, ge=1024, le=10_485_760)

    # AI Provider configuration (never hardcode secrets)
    llm_provider: str = "mock"
    llm_api_key: str = ""
    llm_model: str = "gemini-2.0-flash"
    llm_base_url: str = ""
    llm_timeout_seconds: float = Field(default=30.0, ge=1.0, le=120.0)
    llm_max_response_bytes: int = Field(default=131_072, ge=1024, le=1_048_576)
    llm_max_retries: int = Field(default=1, ge=0, le=3)
    llm_temperature: float = Field(default=0.1, ge=0.0, le=1.0)

    @property
    def normalized_llm_provider(self) -> str:
        return self.llm_provider.strip().lower()

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]

    @property
    def ai_provider_configured(self) -> bool:
        provider = self.normalized_llm_provider
        if provider == "mock":
            return True
        if provider in {"gemini", "openai", "openai_compatible"}:
            return bool(self.llm_api_key.strip())
        return False


settings = Settings()
