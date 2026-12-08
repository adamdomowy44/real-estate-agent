from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application runtime configuration loaded from environment variables or .env."""

    app_name: str = "Real Estate Agent"
    app_env: Literal["prototype", "staging", "production"] = "prototype"
    db_backend: Literal["tinydb", "postgres"] = "tinydb"
    db_path: str = "db.json"
    database_url: str = "postgresql+asyncpg://app:changeme_in_production@localhost:5432/real_estate_agent"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
