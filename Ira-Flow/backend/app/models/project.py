"""Entidades Project, ProjectMemory (v1), RevisionHistory e AnalysisRun."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, new_uuid, utcnow

if TYPE_CHECKING:
    from app.models.bible import Character, Environment, VisualReference
    from app.models.generation import GeneratedAsset, GenerationJob
    from app.models.scene import Scene
    from app.models.script import Script


class Project(TimestampMixin, Base):
    """Projeto audiovisual no estúdio IRA FLOW."""

    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(220), nullable=False, unique=True, index=True)
    logline: Mapped[str | None] = mapped_column(Text, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    genre: Mapped[str | None] = mapped_column(String(80), nullable=True)
    visual_style: Mapped[str] = mapped_column(
        String(160), nullable=False, default="Realismo cinematográfico 35mm"
    )
    aspect_ratio: Mapped[str] = mapped_column(String(20), nullable=False, default="16:9")
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="draft")
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    memory: Mapped[ProjectMemory | None] = relationship(
        back_populates="project", uselist=False, cascade="all, delete-orphan"
    )
    scripts: Mapped[list[Script]] = relationship(
        back_populates="project", cascade="all, delete-orphan", order_by="Script.created_at.desc()"
    )
    characters: Mapped[list[Character]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    environments: Mapped[list[Environment]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    references: Mapped[list[VisualReference]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    scenes: Mapped[list[Scene]] = relationship(
        back_populates="project", cascade="all, delete-orphan", order_by="Scene.scene_number"
    )
    generation_jobs: Mapped[list[GenerationJob]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    generated_assets: Mapped[list[GeneratedAsset]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    analysis_runs: Mapped[list[AnalysisRun]] = relationship(
        back_populates="project", cascade="all, delete-orphan", order_by="AnalysisRun.created_at.desc()"
    )


class ProjectMemory(TimestampMixin, Base):
    """Memória visual e estética permanente isolada por projeto (1:1 com Project)."""

    __tablename__ = "project_memories"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    creative_direction: Mapped[str | None] = mapped_column(Text, nullable=True)
    cinematic_tone: Mapped[str | None] = mapped_column(Text, nullable=True)
    color_palette: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    lighting_bible: Mapped[str | None] = mapped_column(Text, nullable=True)
    camera_language: Mapped[str | None] = mapped_column(Text, nullable=True)
    visual_references_summary: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    recurring_objects: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON, nullable=False, default=list
    )
    character_identities: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON, nullable=False, default=list
    )
    environment_profiles: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON, nullable=False, default=list
    )
    previous_decisions: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON, nullable=False, default=list
    )
    continuity_rules: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    active_skills: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=lambda: ["cinematic-realism", "visual-continuity", "cinematic-direction"],
    )
    aesthetic_approved: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    project: Mapped[Project] = relationship(back_populates="memory")


class RevisionHistory(Base):
    """Histórico imutável de alterações, aprovações e eventos importantes."""

    __tablename__ = "revision_histories"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    project_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True
    )
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    entity_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(60), nullable=False)
    summary: Mapped[str] = mapped_column(String(300), nullable=False)
    actor: Mapped[str] = mapped_column(String(80), nullable=False, default="studio-user")
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    snapshot: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False, index=True
    )


class AnalysisRun(TimestampMixin, Base):
    """Rastreamento em tempo real da execução do pipeline de agentes sobre um roteiro."""

    __tablename__ = "analysis_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    script_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scripts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="queued")
    current_stage: Mapped[str] = mapped_column(String(80), nullable=False, default="pending")
    current_agent: Mapped[str] = mapped_column(String(120), nullable=False, default="Aguardando")
    progress_percent: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    stages: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    model_requested: Mapped[str | None] = mapped_column(String(160), nullable=True)
    model_used: Mapped[str | None] = mapped_column(String(160), nullable=True)
    total_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_code: Mapped[str | None] = mapped_column(String(80), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    project: Mapped[Project] = relationship(back_populates="analysis_runs")
