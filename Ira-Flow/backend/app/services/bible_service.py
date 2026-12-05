"""Serviço para Character Bible, Environment Bible e VisualReference."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.bible import Character, Environment, VisualReference
from app.models.project import Project
from app.schemas.bible import (
    CharacterCreate,
    CharacterUpdate,
    EnvironmentCreate,
    EnvironmentUpdate,
    VisualReferenceCreate,
)
from app.services.history_service import record_revision


class BibleService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def _ensure_project(self, project_id: str) -> Project:
        project = self.db.query(Project).filter(Project.id == project_id).first()
        if project is None:
            raise NotFoundError(f"Projeto '{project_id}' não encontrado.")
        return project

    # --- Characters ---
    def list_characters(self, project_id: str | None = None) -> list[Character]:
        query = self.db.query(Character)
        if project_id:
            query = query.filter(Character.project_id == project_id)
        return query.order_by(Character.name.asc()).all()

    def get_character(self, character_id: str) -> Character:
        obj = self.db.query(Character).filter(Character.id == character_id).first()
        if obj is None:
            raise NotFoundError(f"Personagem '{character_id}' não encontrado.")
        return obj

    def create_character(self, data: CharacterCreate) -> Character:
        self._ensure_project(data.project_id)
        character = Character(**data.model_dump(), version=1)
        self.db.add(character)
        self.db.flush()

        record_revision(
            self.db,
            project_id=character.project_id,
            entity_type="character",
            entity_id=character.id,
            action="created",
            summary=f"Personagem '{character.name}' adicionado à Character Bible.",
            version=1,
            snapshot={"name": character.name, "is_approved": character.is_approved},
        )
        self.db.commit()
        self.db.refresh(character)
        return character

    def update_character(self, character_id: str, data: CharacterUpdate) -> Character:
        character = self.get_character(character_id)
        changes = data.model_dump(exclude_unset=True)
        for field, value in changes.items():
            setattr(character, field, value)
        character.version += 1

        record_revision(
            self.db,
            project_id=character.project_id,
            entity_type="character",
            entity_id=character.id,
            action="approved" if changes.get("is_approved") else "updated",
            summary=f"Personagem '{character.name}' atualizado (v{character.version}).",
            version=character.version,
            snapshot=changes,
        )
        self.db.commit()
        self.db.refresh(character)
        return character

    def delete_character(self, character_id: str) -> None:
        character = self.get_character(character_id)
        self.db.delete(character)
        self.db.commit()

    # --- Environments ---
    def list_environments(self, project_id: str | None = None) -> list[Environment]:
        query = self.db.query(Environment)
        if project_id:
            query = query.filter(Environment.project_id == project_id)
        return query.order_by(Environment.name.asc()).all()

    def get_environment(self, environment_id: str) -> Environment:
        obj = self.db.query(Environment).filter(Environment.id == environment_id).first()
        if obj is None:
            raise NotFoundError(f"Ambiente '{environment_id}' não encontrado.")
        return obj

    def create_environment(self, data: EnvironmentCreate) -> Environment:
        self._ensure_project(data.project_id)
        env = Environment(**data.model_dump(), version=1)
        self.db.add(env)
        self.db.flush()

        record_revision(
            self.db,
            project_id=env.project_id,
            entity_type="environment",
            entity_id=env.id,
            action="created",
            summary=f"Ambiente '{env.name}' adicionado à Environment Bible.",
            version=1,
            snapshot={"name": env.name, "is_approved": env.is_approved},
        )
        self.db.commit()
        self.db.refresh(env)
        return env

    def update_environment(self, environment_id: str, data: EnvironmentUpdate) -> Environment:
        env = self.get_environment(environment_id)
        changes = data.model_dump(exclude_unset=True)
        for field, value in changes.items():
            setattr(env, field, value)
        env.version += 1

        record_revision(
            self.db,
            project_id=env.project_id,
            entity_type="environment",
            entity_id=env.id,
            action="approved" if changes.get("is_approved") else "updated",
            summary=f"Ambiente '{env.name}' atualizado (v{env.version}).",
            version=env.version,
            snapshot=changes,
        )
        self.db.commit()
        self.db.refresh(env)
        return env

    def delete_environment(self, environment_id: str) -> None:
        env = self.get_environment(environment_id)
        self.db.delete(env)
        self.db.commit()

    # --- Visual References ---
    def list_references(self, project_id: str | None = None) -> list[VisualReference]:
        query = self.db.query(VisualReference)
        if project_id:
            query = query.filter(VisualReference.project_id == project_id)
        return query.order_by(VisualReference.created_at.desc()).all()

    def create_reference(self, data: VisualReferenceCreate) -> VisualReference:
        self._ensure_project(data.project_id)
        approved_at = (
            datetime.now(timezone.utc).isoformat() if data.is_source_of_truth else None
        )
        ref = VisualReference(**data.model_dump(), approved_at=approved_at)
        self.db.add(ref)
        self.db.flush()

        record_revision(
            self.db,
            project_id=ref.project_id,
            entity_type="visual_reference",
            entity_id=ref.id,
            action="created",
            summary=f"Referência visual '{ref.title}' registrada.",
            version=1,
            snapshot={"is_source_of_truth": ref.is_source_of_truth},
        )
        self.db.commit()
        self.db.refresh(ref)
        return ref

    def delete_reference(self, reference_id: str) -> None:
        ref = self.db.query(VisualReference).filter(VisualReference.id == reference_id).first()
        if ref is None:
            raise NotFoundError(f"Referência '{reference_id}' não encontrada.")
        self.db.delete(ref)
        self.db.commit()
