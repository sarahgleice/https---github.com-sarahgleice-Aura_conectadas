"""Dependências compartilhadas pelos endpoints FastAPI."""

from __future__ import annotations

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.storage import LocalStorageService
from app.database.session import get_db


def get_app_settings() -> Settings:
    return get_settings()


def get_storage_service(
    settings: Settings = Depends(get_app_settings),
) -> LocalStorageService:
    storage = LocalStorageService(settings.resolved_storage_path())
    storage.ensure_base_structure()
    return storage


def get_db_session(db: Session = Depends(get_db)) -> Session:
    return db
