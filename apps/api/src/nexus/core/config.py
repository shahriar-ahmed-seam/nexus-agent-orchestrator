"""Application settings.

All configuration is environment-driven. Defaults are tuned for local docker-compose
development. Production deployments override via real env vars or a secrets manager.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly-typed settings loaded from environment / .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- App ---
    env: Literal["development", "staging", "production", "test"] = Field(
        default="development", alias="NEXUS_ENV"
    )
    log_level: str = Field(default="INFO", alias="NEXUS_LOG_LEVEL")
    api_host: str = Field(default="0.0.0.0", alias="NEXUS_API_HOST")
    api_port: int = Field(default=8000, alias="NEXUS_API_PORT")
    cors_origins: str = Field(default="http://localhost:3000", alias="NEXUS_CORS_ORIGINS")

    # --- Database ---
    database_url: str = Field(
        default="postgresql+asyncpg://nexus:nexus_dev_password@localhost:5432/nexus",
        alias="DATABASE_URL",
    )

    # --- LLM / Embeddings ---
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_chat_model: str = Field(default="gpt-4o-mini", alias="OPENAI_CHAT_MODEL")
    openai_embedding_model: str = Field(
        default="text-embedding-3-small", alias="OPENAI_EMBEDDING_MODEL"
    )
    embedding_dim: int = Field(default=1536, alias="NEXUS_EMBEDDING_DIM")

    # --- Tools ---
    google_api_key: str = Field(default="", alias="GOOGLE_API_KEY")
    google_cse_id: str = Field(default="", alias="GOOGLE_CSE_ID")

    # --- LangGraph ---
    token_stream_coalesce_ms: int = Field(default=30, alias="NEXUS_TOKEN_COALESCE_MS")

    @field_validator("cors_origins")
    @classmethod
    def _strip_origins(cls, v: str) -> str:
        return ",".join(o.strip() for o in v.split(",") if o.strip())

    @property
    def cors_origin_list(self) -> list[str]:
        return [o for o in self.cors_origins.split(",") if o]

    @property
    def has_openai(self) -> bool:
        return bool(self.openai_api_key)

    @property
    def has_google_search(self) -> bool:
        return bool(self.google_api_key and self.google_cse_id)

    @property
    def sync_database_url(self) -> str:
        """Synchronous URL (psycopg) used by Alembic offline mode."""
        return self.database_url.replace("+asyncpg", "+psycopg")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Process-wide settings singleton."""
    return Settings()
