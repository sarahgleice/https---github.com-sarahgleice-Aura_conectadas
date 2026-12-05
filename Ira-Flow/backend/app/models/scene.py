"""Entidade Scene (Storyboard completo MVP 0.2) e associações N:N."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, new_uuid

if TYPE_CHECKING:
    from app.models.bible import Character, Environment, VisualReference
    from app.models.generation import GeneratedAsset, GenerationJob
    from app.models.project import Project
    from app.models.script import Script


class SceneCharacter(Base):
    """Vínculo N:N entre cena e personagens presentes."""

    __tablename__ = "scene_characters"

    scene_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scenes.id", ondelete="CASCADE"), primary_key=True
    )
    character_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("characters.id", ondelete="CASCADE"), primary_key=True
    )
    role_in_scene: Mapped[str | None] = mapped_column(String(120), nullable=True)


class SceneEnvironment(Base):
    """Vínculo N:N entre cena e ambientes utilizados."""

    __tablename__ = "scene_environments"

    scene_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scenes.id", ondelete="CASCADE"), primary_key=True
    )
    environment_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("environments.id", ondelete="CASCADE"), primary_key=True
    )


class SceneReference(Base):
    """Vínculo N:N entre cena e referências visuais aprovadas."""

    __tablename__ = "scene_references"

    scene_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scenes.id", ondelete="CASCADE"), primary_key=True
    )
    reference_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("visual_references.id", ondelete="CASCADE"), primary_key=True
    )


class Scene(TimestampMixin, Base):
    """Cena cinematográfica decupada, auditada e pronta para storyboard e geração."""

    __tablename__ = "scenes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    script_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scripts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    scene_number: Mapped[int] = mapped_column(Integer, nullable=False)
    slugline: Mapped[str] = mapped_column(String(220), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)

    # Contexto narrativo e fidelidade ao roteiro (MVP 0.2)
    narrative_summary: Mapped[str] = mapped_column(Text, nullable=False)
    narrative_context: Mapped[str] = mapped_column(Text, nullable=False, default="")
    original_script_excerpt: Mapped[str | None] = mapped_column(Text, nullable=True)
    location: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    time_of_day: Mapped[str] = mapped_column(String(80), nullable=False, default="")
    emotional_tone: Mapped[str] = mapped_column(String(120), nullable=False, default="")

    # Direção Cinematográfica (Agentes 03 e 05 + Skills 01 e 03)
    shot_type: Mapped[str] = mapped_column(String(60), nullable=False, default="MS")
    framing: Mapped[str] = mapped_column(String(160), nullable=False, default="")
    lens: Mapped[str] = mapped_column(String(80), nullable=False, default="35mm cinema prime")
    camera_angle: Mapped[str] = mapped_column(String(60), nullable=False, default="eye-level")
    depth_of_field: Mapped[str] = mapped_column(String(120), nullable=False, default="")
    camera_movement: Mapped[str] = mapped_column(String(80), nullable=False, default="static")
    composition: Mapped[str] = mapped_column(Text, nullable=False, default="")
    character_blocking: Mapped[str] = mapped_column(Text, nullable=False, default="")
    main_action: Mapped[str] = mapped_column(Text, nullable=False, default="")
    secondary_actions: Mapped[str | None] = mapped_column(Text, nullable=True)
    lighting: Mapped[str] = mapped_column(Text, nullable=False, default="")
    color_temperature: Mapped[str] = mapped_column(String(100), nullable=False, default="")
    color_palette: Mapped[str] = mapped_column(String(240), nullable=False, default="")
    atmosphere: Mapped[str] = mapped_column(Text, nullable=False, default="")
    visual_description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    duration_seconds: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    transition_in: Mapped[str] = mapped_column(String(60), nullable=False, default="cut")
    transition_out: Mapped[str] = mapped_column(String(60), nullable=False, default="cut")
    continuity_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Supervisão Visual e Skills (Agente 04 + Skill 02)
    continuity_status: Mapped[str] = mapped_column(String(40), nullable=False, default="pending")
    continuity_warnings: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    confirmed_traits: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    undefined_traits: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    applied_skills: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)

    # Compilação Universal e Preview de Provedor (Agente 06)
    compiled_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    negative_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    structured_prompt: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    provider_payload_preview: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    # Aprovação e Versionamento
    approval_status: Mapped[str] = mapped_column(String(40), nullable=False, default="pending_review")
    director_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    project: Mapped[Project] = relationship(back_populates="scenes")
    script: Mapped[Script] = relationship(back_populates="scenes")
    characters: Mapped[list[Character]] = relationship(secondary="scene_characters")
    environments: Mapped[list[Environment]] = relationship(secondary="scene_environments")
    references: Mapped[list[VisualReference]] = relationship(secondary="scene_references")
    generation_jobs: Mapped[list[GenerationJob]] = relationship(
        back_populates="scene", cascade="all, delete-orphan"
    )
    generated_assets: Mapped[list[GeneratedAsset]] = relationship(
        back_populates="scene", cascade="all, delete-orphan"
    )
