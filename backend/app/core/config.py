"""Application configuration loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    APP_NAME: str = "KidShield"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    JWT_SECRET_KEY: str = "kidshield-dev-only-secret-change-in-production-64-chars-min"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_RESET_EXPIRE_MINUTES: int = 30

    DATABASE_URL: str = f"sqlite:///{(ROOT_DIR / 'backend' / 'kidshield_dev.db').as_posix()}"

    ALLOWED_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    ATTACHMENT_STORAGE_DIR: str = str(ROOT_DIR / "backend" / "storage" / "attachments")
    MAX_ATTACHMENT_BYTES: int = 5 * 1024 * 1024

    ML_MODEL_DIR: str = str(ROOT_DIR / "ml-engine" / "saved_models")
    ACTIVE_MODEL_NAME: str = "tfidf_logreg_v1"

    URL_ENABLE_LIVE_HEAD_CHECK: bool = False
    URL_CHECK_TIMEOUT_SECONDS: float = 3.0
    URL_MAX_RESPONSE_BYTES: int = 262144
    THREAT_INTEL_API_KEY: str = ""

    RATE_LIMIT_DEFAULT: str = "120/minute"
    RATE_LIMIT_AUTH: str = "15/minute"
    RATE_LIMIT_ANALYZE: str = "40/minute"

    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def _normalize_postgres_url(cls, value: str) -> str:
        if isinstance(value, str):
            if value.startswith("postgres://"):
                return "postgresql+psycopg://" + value[len("postgres://") :]
            if value.startswith("postgresql://"):
                return "postgresql+psycopg://" + value[len("postgresql://") :]
        return value

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
