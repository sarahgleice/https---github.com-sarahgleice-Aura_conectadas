"""Base declarativa SQLAlchemy, UUIDs e mixins de timestamp."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utcnow() -> datetime:
    """Retorna timestamp UTC timezone-aware."""
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    """Gera identificador UUID4 em string compatível com SQLite e PostgreSQL."""
    return str(uuid.uuid4())


class Base(DeclarativeBase):
    """Classe base para todos os modelos ORM do IRA FLOW."""


class TimestampMixin:
    """Mixin padrão com datas de criação e atualização."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )
