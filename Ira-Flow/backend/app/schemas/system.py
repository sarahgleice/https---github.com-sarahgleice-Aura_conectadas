"""Schemas de status do sistema, catálogo de modelos, dashboard, skills e agentes."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from app.schemas.project import ProjectRead, RevisionHistoryRead


class HealthRead(BaseModel):
    status: str
    app_name: str
    version: str
    environment: str


class SystemStatusRead(BaseModel):
    app_name: str
    version: str
    environment: str
    database_dialect: str
    storage_path: str
    openrouter_configured: bool
    openrouter_base_url: str
    openrouter_default_model: str
    openrouter_timeout_seconds: float
    openrouter_max_retries: int
    role_models: dict[str, dict[str, Any]] = Field(default_factory=dict)
    ffmpeg_available: bool
    skills_loaded: int
    video_generation_mode: str


class ModelsCatalogRead(BaseModel):
    openrouter_configured: bool
    default_model: str
    role_models: dict[str, dict[str, Any]]
    available_models: list[dict[str, Any]] = Field(default_factory=list)


class DashboardMetricsRead(BaseModel):
    projects_count: int
    scripts_count: int
    scenes_count: int
    approved_scenes_count: int
    characters_count: int
    environments_count: int
    prepared_jobs_count: int
    generated_assets_count: int


class DashboardRead(BaseModel):
    metrics: DashboardMetricsRead
    recent_projects: list[ProjectRead] = Field(default_factory=list)
    recent_activities: list[RevisionHistoryRead] = Field(default_factory=list)
    openrouter_configured: bool
    ffmpeg_available: bool


class SkillInfoRead(BaseModel):
    slug: str
    name: str
    version: str
    description: str
    file_path: str
    content: str


class AgentInfoRead(BaseModel):
    order: int
    slug: str
    name: str
    role: str
    status: str  # active | baseline | planned
    description: str
    skills_used: list[str] = Field(default_factory=list)
