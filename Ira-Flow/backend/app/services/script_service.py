"""Serviço de gerenciamento de roteiros versionados."""

from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.project import Project
from app.models.script import Script
from app.schemas.script import ScriptCreate, ScriptUpdate
from app.services.history_service import record_revision


class ScriptService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_scripts(self, project_id: str | None = None) -> list[Script]:
        query = self.db.query(Script)
        if project_id:
            query = query.filter(Script.project_id == project_id)
        return query.order_by(Script.created_at.desc()).all()

    def get_script(self, script_id: str) -> Script:
        script = self.db.query(Script).filter(Script.id == script_id).first()
        if script is None:
            raise NotFoundError(f"Roteiro '{script_id}' não encontrado.")
        return script

    def create_script(self, data: ScriptCreate) -> Script:
        project = self.db.query(Project).filter(Project.id == data.project_id).first()
        if project is None:
            raise NotFoundError(f"Projeto '{data.project_id}' não encontrado.")

        max_version = (
            self.db.query(func.max(Script.version))
            .filter(Script.project_id == data.project_id)
            .scalar()
            or 0
        )

        script = Script(
            project_id=data.project_id,
            title=data.title.strip(),
            version=int(max_version) + 1,
            language=data.language,
            raw_content=data.raw_content.strip(),
            status="draft",
        )
        self.db.add(script)
        self.db.flush()

        record_revision(
            self.db,
            project_id=project.id,
            entity_type="script",
            entity_id=script.id,
            action="created",
            summary=f"Roteiro '{script.title}' (v{script.version}) adicionado.",
            version=script.version,
            snapshot={"title": script.title, "length": len(script.raw_content)},
        )
        self.db.commit()
        self.db.refresh(script)
        return script

    def update_script(self, script_id: str, data: ScriptUpdate) -> Script:
        script = self.get_script(script_id)
        changes = data.model_dump(exclude_unset=True)
        for field, value in changes.items():
            setattr(script, field, value)
        script.version += 1
        if "raw_content" in changes:
            script.status = "draft"
            script.last_error = None

        record_revision(
            self.db,
            project_id=script.project_id,
            entity_type="script",
            entity_id=script.id,
            action="updated",
            summary=f"Roteiro '{script.title}' editado (v{script.version}).",
            version=script.version,
            snapshot={"title": script.title},
        )
        self.db.commit()
        self.db.refresh(script)
        return script

    def delete_script(self, script_id: str) -> None:
        script = self.get_script(script_id)
        self.db.delete(script)
        self.db.commit()
