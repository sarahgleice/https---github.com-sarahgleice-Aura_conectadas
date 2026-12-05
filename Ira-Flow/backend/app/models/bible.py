"""Entidades da Bíblia Visual: Character, Environment e VisualReference."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, new_uuid

if TYPE_CHECKING:
    from app.models.project import Project


class Character(TimestampMixin, Base):
    """Character Bible: identidade visual permanente de um personagem."""

    __tablename__ = "characters"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    role: Mapped[str | None] = mapped_column(String(120), nullable=True)
    apparent_age: Mapped[str | None] = mapped_column(String(60), nullable=True)
    physical_description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    hair_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    wardrobe: Mapped[str | None] = mapped_column(Text, nullable=True)
    accessories: Mapped[str | None] = mapped_column(Text, nullable=True)
    personality_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    continuity_rules: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_approved: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    project: Mapped[Project] = relationship(back_populates="characters")
    references: Mapped[list[VisualReference]] = relationship(
        back_populates="character", cascade="all, delete-orphan"
    )


class Environment(TimestampMixin, Base):
    """Environment Bible: especificações permanentes de uma locação/ambiente."""

    __tablename__ = "environments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    location_type: Mapped[str] = mapped_column(String(40), nullable=False, default="INT")
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    architecture_style: Mapped[str | None] = mapped_column(Text, nullable=True)
    key_props: Mapped[str | None] = mapped_column(Text, nullable=True)
    lighting_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    time_of_day: Mapped[str | None] = mapped_column(String(80), nullable=True)
    weather_atmosphere: Mapped[str | None] = mapped_column(String(140), nullable=True)
    color_palette: Mapped[str | None] = mapped_column(String(200), nullable=True)
    continuity_rules: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_approved: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    project: Mapped[Project] = relationship(back_populates="environments")
    references: Mapped[list[VisualReference]] = relationship(
        back_populates="environment", cascade="all, delete-orphan"
    )


class VisualReference(TimestampMixin, Base):
    """Referência visual aprovada como fonte de verdade para personagem ou ambiente."""

    __tablename__ = "visual_references"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    character_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("characters.id", ondelete="SET NULL"), nullable=True
    )
    environment_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("environments.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    reference_type: Mapped[str] = mapped_column(String(50), nullable=False, default="character")
    file_path: Mapped[str | None] = mapped_column(String(400), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    is_source_of_truth: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    approved_at: Mapped[str | None] = mapped_column(String(40), nullable=True)

    project: Mapped[Project] = relationship(back_populates="references")
    character: Mapped[Character | None] = relationship(back_populates="references")
    environment: Mapped[Environment | None] = relationship(back_populates="references")
