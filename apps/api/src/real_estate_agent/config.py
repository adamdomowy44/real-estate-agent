from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application runtime configuration loaded from environment variables or .env."""

    app_name: str = "Real Estate Agent"
    app_env: Literal["prototype", "staging", "production"] = "prototype"
    db_backend: Literal["tinydb", "postgres"] = "tinydb"
    db_path: str = "db.json"
    database_url: str = "postgresql+asyncpg://app:changeme_in_production@localhost:5432/real_estate_agent"
    redis_url: str = "redis://localhost:6379/0"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Hatchet orchestration (C:\GitHub\_space_Antigravity\unity-platform\hatchet-bundle over hatchet-net)
    # Multi-App isolation: tenant per app/env + prefixed keys (ADR-Unity-001).
    hatchet_client_token: str | None = None
    hatchet_client_host_port: str = "hatchet:7077"
    hatchet_client_tls_strategy: Literal["none", "tls", "mtls"] = "none"
    hatchet_app_prefix: str = "rea"
    hatchet_worker_pool: str = "rea-python-pool"
    hatchet_rpm_limit_key: str = "rea:external-global-rpm"
    external_global_rpm_limit: int = 15

    # LLM gateway (Instructor + LiteLLM Router, distinct providers MOD-01 -> MOD-02)
    llm_main_model: str | None = None
    llm_main_api_key: str | None = None
    llm_fb1_model: str | None = None
    llm_fb1_api_key: str | None = None
    llm_budget_usd_per_workspace: float | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @field_validator("llm_budget_usd_per_workspace", mode="before")
    @classmethod
    def _empty_budget_to_none(cls, value: object) -> object:
        """Treat an empty `.env` entry (`LLM_BUDGET_USD_PER_WORKSPACE=`) as unset."""
        if isinstance(value, str) and not value.strip():
            return None
        return value


settings = Settings()
