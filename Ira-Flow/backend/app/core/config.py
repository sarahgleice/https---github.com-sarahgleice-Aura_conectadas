"""Configuração centralizada e validada do IRA FLOW."""

from __future__ import annotations

import shutil
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Raiz de Ira-Flow/ (backend/app/core/config.py -> parents[3])
PROJECT_ROOT: Path = Path(__file__).resolve().parents[3]
BACKEND_ROOT: Path = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Configurações da aplicação carregadas de variáveis de ambiente ou `.env`."""

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    APP_NAME: str = "IRA FLOW Studio API"
    APP_VERSION: str = "0.2.0"
    APP_ENV: Literal["development", "staging", "production", "test"] = "development"

    # OpenRouter (LLM)
    OPENROUTER_API_KEY: str | None = None
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    OPENROUTER_DEFAULT_MODEL: str = "google/gemini-2.5-flash"
    OPENROUTER_TIMEOUT_SECONDS: float = Field(default=90.0, ge=5.0, le=300.0)
    OPENROUTER_MAX_RETRIES: int = Field(default=3, ge=0, le=6)
    OPENROUTER_RETRY_BASE_DELAY: float = Field(default=1.5, ge=0.0, le=30.0)

    # Overrides opcionais de modelo por papel de agente
    OPENROUTER_SCRIPT_ANALYST_MODEL: str | None = None
    OPENROUTER_CREATIVE_DIRECTOR_MODEL: str | None = None
    OPENROUTER_SCENE_ARCHITECT_MODEL: str | None = None
    OPENROUTER_CINEMATOGRAPHER_MODEL: str | None = None
    OPENROUTER_PROMPT_ENGINEER_MODEL: str | None = None

    # Banco de Dados e Storage
    DATABASE_URL: str = "sqlite:///./storage/ira_flow.db"
    STORAGE_PATH: str = "./storage"

    # Segurança / CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    @field_validator(
        "OPENROUTER_API_KEY",
        "OPENROUTER_SCRIPT_ANALYST_MODEL",
        "OPENROUTER_CREATIVE_DIRECTOR_MODEL",
        "OPENROUTER_SCENE_ARCHITECT_MODEL",
        "OPENROUTER_CINEMATOGRAPHER_MODEL",
        "OPENROUTER_PROMPT_ENGINEER_MODEL",
        mode="before",
    )
    @classmethod
    def normalize_optional_str(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = str(value).strip()
        return cleaned if cleaned else None

    @field_validator("OPENROUTER_BASE_URL")
    @classmethod
    def validate_openrouter_base_url(cls, value: str) -> str:
        cleaned = value.strip().rstrip("/")
        if not cleaned.startswith(("http://", "https://")):
            raise ValueError(
                "OPENROUTER_BASE_URL deve iniciar com http:// ou https://"
            )
        return cleaned

    @property
    def project_root(self) -> Path:
        return PROJECT_ROOT

    @property
    def skills_dir(self) -> Path:
        return PROJECT_ROOT / ".agents" / "skills"

    def is_openrouter_configured(self) -> bool:
        return bool(self.OPENROUTER_API_KEY)

    def role_model_overrides(self) -> dict[str, str | None]:
        return {
            "script_analyst": self.OPENROUTER_SCRIPT_ANALYST_MODEL,
            "creative_director": self.OPENROUTER_CREATIVE_DIRECTOR_MODEL,
            "scene_architect": self.OPENROUTER_SCENE_ARCHITECT_MODEL,
            "cinematographer": self.OPENROUTER_CINEMATOGRAPHER_MODEL,
            "prompt_engineer": self.OPENROUTER_PROMPT_ENGINEER_MODEL,
        }

    def resolved_storage_path(self) -> Path:
        raw = Path(self.STORAGE_PATH)
        if raw.is_absolute():
            return raw
        return (PROJECT_ROOT / raw).resolve()

    def resolved_database_url(self) -> str:
        """Resolve caminhos SQLite relativos a partir da raiz de Ira-Flow."""
        prefix = "sqlite:///"
        if not self.DATABASE_URL.startswith(prefix):
            return self.DATABASE_URL

        raw_path = self.DATABASE_URL[len(prefix) :]
        if raw_path == ":memory:" or raw_path.startswith("file:"):
            return self.DATABASE_URL

        db_path = Path(raw_path)
        if not db_path.is_absolute():
            db_path = (PROJECT_ROOT / db_path).resolve()

        db_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{db_path.as_posix()}"

    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    def check_ffmpeg_available(self) -> bool:
        return shutil.which("ffmpeg") is not None


@lru_cache
def get_settings() -> Settings:
    return Settings()
