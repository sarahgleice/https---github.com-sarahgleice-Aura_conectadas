"""Entidades de Geração Audiovisual: Provider, GenerationJob e GeneratedAsset."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, new_uuid

if TYPE_CHECKING:
    from app.models.project import Project
    from app.models.scene import Scene


class Provider(TimestampMixin, Base):
    """Catálogo persistido de provedores de LLM e geração de vídeo."""

    __tablename__ = "providers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    slug: Mapped[str] = mapped_column(String(80), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(40), nullable=False)  # llm | video
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="planned")
    is_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    base_url: Mapped[str | None] = mapped_column(String(300), nullable=True)
    capabilities: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    pricing_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    documentation_url: Mapped[str | None] = mapped_column(String(400), nullable=True)


class GenerationJob(TimestampMixin, Base):
    """Job assíncrono (ou preparado) de geração audiovisual para uma cena."""

    __tablename__ = "generation_jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    scene_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scenes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    provider_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("providers.id", ondelete="SET NULL"), nullable=True
    )
    provider_slug: Mapped[str] = mapped_column(String(80), nullable=False, default="openrouter-video")
    target_model: Mapped[str] = mapped_column(String(160), nullable=False, default="pending-validation")
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="prepared")
    external_job_id: Mapped[str | None] = mapped_column(String(160), nullable=True)
    request_payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    response_metadata: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    project: Mapped[Project] = relationship(back_populates="generation_jobs")
    scene: Mapped[Scene] = relationship(back_populates="generation_jobs")
    provider: Mapped[Provider | None] = relationship()
    assets: Mapped[list[GeneratedAsset]] = relationship(
        back_populates="generation_job", cascade="all, delete-orphan"
    )


class GeneratedAsset(TimestampMixin, Base):
    """Arquivo de vídeo/imagem realmente gerado e armazenado no projeto."""

    __tablename__ = "generated_assets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    scene_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scenes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    generation_job_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("generation_jobs.id", ondelete="CASCADE"), nullable=False
    )
    asset_type: Mapped[str] = mapped_column(String(40), nullable=False, default="video")
    file_path: Mapped[str] = mapped_column(String(400), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(80), nullable=False, default="video/mp4")
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    resolution: Mapped[str | None] = mapped_column(String(40), nullable=True)
    file_size_bytes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_selected: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    project: Mapped[Project] = relationship(back_populates="generated_assets")
    scene: Mapped[Scene] = relationship(back_populates="generated_assets")
    generation_job: Mapped[GenerationJob] = relationship(back_populates="assets")
