"""Utilitário de auditoria para registrar RevisionHistory."""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.models.project import RevisionHistory


def record_revision(
    db: Session,
    *,
    project_id: str | None,
    entity_type: str,
    entity_id: str,
    action: str,
    summary: str,
    version: int = 1,
    actor: str = "studio-user",
    snapshot: dict[str, Any] | None = None,
) -> RevisionHistory:
    entry = RevisionHistory(
        project_id=project_id,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        summary=summary[:300],
        actor=actor,
        version=version,
        snapshot=snapshot or {},
    )
    db.add(entry)
    return entry
