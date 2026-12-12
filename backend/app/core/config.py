"""Environment-based application configuration (Owner: Arya)."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    log_level: str = "INFO"
    allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    max_request_size_bytes: int = 262_144

    # AI Provider configuration (never hardcode secrets)
    llm_provider: str = "mock"
    llm_api_key: str = ""
    llm_model: str = "gemini-2.0-flash"
    llm_timeout_seconds: int = 30

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]

    @property
    def ai_provider_configured(self) -> bool:
        return self.llm_provider == "mock" or bool(self.llm_api_key.strip())


settings = Settings()
