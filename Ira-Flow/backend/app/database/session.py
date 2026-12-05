"""Gerenciamento de Engine e Sessões SQLAlchemy (SQLite e PostgreSQL)."""

from __future__ import annotations

from collections.abc import Generator
from typing import Any

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


def create_engine_from_url(database_url: str) -> Engine:
    """Cria engine SQLAlchemy configurada para SQLite ou PostgreSQL."""
    is_sqlite = database_url.startswith("sqlite")
    connect_args: dict[str, Any] = {"check_same_thread": False} if is_sqlite else {}
    engine_kwargs: dict[str, Any] = {
        "connect_args": connect_args,
        "future": True,
        "pool_pre_ping": not is_sqlite,
    }
    engine = create_engine(database_url, **engine_kwargs)

    if is_sqlite:
        @event.listens_for(engine, "connect")
        def _enable_sqlite_fk(dbapi_connection: Any, _connection_record: Any) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


_settings = get_settings()
engine: Engine = create_engine_from_url(_settings.resolved_database_url())
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, class_=Session)


def get_db() -> Generator[Session, None, None]:
    """Dependência FastAPI para injeção de sessão de banco por requisição."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
