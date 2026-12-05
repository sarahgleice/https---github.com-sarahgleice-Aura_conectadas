"""Configuração compartilhada de fixtures pytest com banco isolado por teste."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings
from app.core.storage import LocalStorageService
from app.database.base import Base
from app.api.deps import get_app_settings, get_db_session, get_storage_service
from app.main import create_app
from app.providers.registry import seed_default_providers


@pytest.fixture()
def test_env(tmp_path: Path):
    db_file = tmp_path / "test_ira_flow.db"
    storage_dir = tmp_path / "storage"
    storage_dir.mkdir(parents=True, exist_ok=True)

    settings = Settings(
        APP_ENV="test",
        OPENROUTER_API_KEY=None,
        DATABASE_URL=f"sqlite:///{db_file.as_posix()}",
        STORAGE_PATH=str(storage_dir),
    )
    engine = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False},
        future=True,
    )

    @event.listens_for(engine, "connect")
    def _fk(conn, _rec):
        cur = conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

    seed_db = TestingSessionLocal()
    seed_default_providers(seed_db, settings)
    seed_db.close()

    app = create_app()

    def _override_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    def _override_settings():
        return settings

    def _override_storage():
        svc = LocalStorageService(storage_dir)
        svc.ensure_base_structure()
        return svc

    app.dependency_overrides[get_db_session] = _override_db
    app.dependency_overrides[get_app_settings] = _override_settings
    app.dependency_overrides[get_storage_service] = _override_storage

    with TestClient(app) as client:
        yield client, settings, TestingSessionLocal

    engine.dispose()
