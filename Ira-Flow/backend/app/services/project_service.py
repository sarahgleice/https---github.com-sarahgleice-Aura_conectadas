"""Serviço de gerenciamento de projetos e ProjectMemory."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.core.storage import LocalStorageService, slugify
from app.models.bible import Character, Environment
from app.models.project import Project, ProjectMemory, RevisionHistory
from app.models.scene import Scene
from app.models.script import Script
from app.schemas.project import (
    ProjectCreate,
    ProjectDetailRead,
    ProjectMemoryApproveRequest,
    ProjectMemoryUpdate,
    ProjectUpdate,
)
from app.services.history_service import record_revision


class ProjectService:
    def __init__(self, db: Session, storage: LocalStorageService) -> None:
        self.db = db
        self.storage = storage

    def _unique_slug(self, title: str) -> str:
        base = slugify(title)
        candidate = base
        counter = 2
        while self.db.query(Project).filter(Project.slug == candidate).first() is not None:
            candidate = f"{base}-{counter}"
            counter += 1
        return candidate

    def list_projects(self) -> list[Project]:
        return self.db.query(Project).order_by(Project.updated_at.desc()).all()

    def get_project(self, project_id: str) -> Project:
        project = self.db.query(Project).filter(Project.id == project_id).first()
        if project is None:
            raise NotFoundError(f"Projeto '{project_id}' não encontrado.")
        return project

    def get_project_detail(self, project_id: str) -> ProjectDetailRead:
        project = self.get_project(project_id)
        scripts_count = (
            self.db.query(func.count(Script.id)).filter(Script.project_id == project.id).scalar() or 0
        )
        scenes_count = (
            self.db.query(func.count(Scene.id)).filter(Scene.project_id == project.id).scalar() or 0
        )
        approved_scenes_count = (
            self.db.query(func.count(Scene.id))
            .filter(Scene.project_id == project.id, Scene.approval_status == "approved")
            .scalar()
            or 0
        )
        characters_count = (
            self.db.query(func.count(Character.id))
            .filter(Character.project_id == project.id)
            .scalar()
            or 0
        )
        environments_count = (
            self.db.query(func.count(Environment.id))
            .filter(Environment.project_id == project.id)
            .scalar()
            or 0
        )

        detail = ProjectDetailRead.model_validate(project)
        detail.scripts_count = int(scripts_count)
        detail.scenes_count = int(scenes_count)
        detail.approved_scenes_count = int(approved_scenes_count)
        detail.characters_count = int(characters_count)
        detail.environments_count = int(environments_count)
        return detail

    def create_project(self, data: ProjectCreate) -> Project:
        project = Project(
            title=data.title.strip(),
            slug=self._unique_slug(data.title),
            logline=data.logline,
            description=data.description,
            genre=data.genre,
            visual_style=data.visual_style,
            aspect_ratio=data.aspect_ratio,
            status="draft",
            version=1,
        )
        self.db.add(project)
        self.db.flush()

        memory = ProjectMemory(
            project_id=project.id,
            creative_direction=f"Estilo visual base: {project.visual_style}",
            color_palette=[],
            continuity_rules=[
                "Preservar Character Bible e Environment Bible aprovadas como fonte de verdade."
            ],
            active_skills=["cinematic-realism", "visual-continuity", "cinematic-direction"],
            version=1,
        )
        self.db.add(memory)

        self.storage.ensure_project_workspace(project.id, project.title)

        record_revision(
            self.db,
            project_id=project.id,
            entity_type="project",
            entity_id=project.id,
            action="created",
            summary=f"Projeto '{project.title}' criado no estúdio.",
            version=1,
            snapshot={"title": project.title, "visual_style": project.visual_style},
        )
        self.db.commit()
        self.db.refresh(project)
        return project

    def update_project(self, project_id: str, data: ProjectUpdate) -> Project:
        project = self.get_project(project_id)
        changes = data.model_dump(exclude_unset=True)
        for field, value in changes.items():
            setattr(project, field, value)
        project.version += 1

        record_revision(
            self.db,
            project_id=project.id,
            entity_type="project",
            entity_id=project.id,
            action="updated",
            summary=f"Projeto '{project.title}' atualizado (v{project.version}).",
            version=project.version,
            snapshot=changes,
        )
        self.db.commit()
        self.db.refresh(project)
        return project

    def delete_project(self, project_id: str) -> None:
        project = self.get_project(project_id)
        self.db.delete(project)
        self.db.commit()

    def get_memory(self, project_id: str) -> ProjectMemory:
        self.get_project(project_id)
        memory = (
            self.db.query(ProjectMemory)
            .filter(ProjectMemory.project_id == project_id)
            .first()
        )
        if memory is None:
            memory = ProjectMemory(project_id=project_id)
            self.db.add(memory)
            self.db.commit()
            self.db.refresh(memory)
        return memory

    def update_memory(self, project_id: str, data: ProjectMemoryUpdate) -> ProjectMemory:
        memory = self.get_memory(project_id)
        changes = data.model_dump(exclude_unset=True)
        for field, value in changes.items():
            setattr(memory, field, value)
        memory.version += 1

        record_revision(
            self.db,
            project_id=project_id,
            entity_type="project_memory",
            entity_id=memory.id,
            action="updated",
            summary=f"Memória visual do projeto atualizada (v{memory.version}).",
            version=memory.version,
            snapshot=changes,
        )
        self.db.commit()
        self.db.refresh(memory)
        return memory

    def approve_memory(
        self, project_id: str, req: ProjectMemoryApproveRequest
    ) -> ProjectMemory:
        memory = self.get_memory(project_id)
        memory.aesthetic_approved = req.approved
        memory.version += 1

        decisions = list(memory.previous_decisions or [])
        decisions.append(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "action": "aesthetic_approved" if req.approved else "aesthetic_unlocked",
                "note": req.decision_note
                or (
                    "Direção estética e memória visual bloqueadas como fonte de verdade."
                    if req.approved
                    else "Direção estética liberada para nova síntese."
                ),
            }
        )
        memory.previous_decisions = decisions[-30:]

        record_revision(
            self.db,
            project_id=project_id,
            entity_type="project_memory",
            entity_id=memory.id,
            action="approved" if req.approved else "unlocked",
            summary=(
                f"Direção estética do projeto aprovada e protegida (v{memory.version})."
                if req.approved
                else f"Direção estética desbloqueada para revisão (v{memory.version})."
            ),
            version=memory.version,
            snapshot={"aesthetic_approved": req.approved},
        )
        self.db.commit()
        self.db.refresh(memory)
        return memory

    def list_history(self, project_id: str, limit: int = 50) -> list[RevisionHistory]:
        self.get_project(project_id)
        return (
            self.db.query(RevisionHistory)
            .filter(RevisionHistory.project_id == project_id)
            .order_by(RevisionHistory.created_at.desc())
            .limit(limit)
            .all()
        )
