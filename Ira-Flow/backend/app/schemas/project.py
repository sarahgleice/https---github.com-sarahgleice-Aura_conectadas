"""Schemas de Project, ProjectMemory (v1) e RevisionHistory."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ProjectCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    logline: str | None = Field(default=None, max_length=1000)
    description: str | None = None
    genre: str | None = Field(default=None, max_length=80)
    visual_style: str = Field(
        default="Realismo cinematográfico 35mm", min_length=2, max_length=160
    )
    aspect_ratio: str = Field(default="16:9", max_length=20)


class ProjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    logline: str | None = None
    description: str | None = None
    genre: str | None = Field(default=None, max_length=80)
    visual_style: str | None = Field(default=None, max_length=160)
    aspect_ratio: str | None = Field(default=None, max_length=20)
    status: str | None = Field(default=None, max_length=40)


class ProjectMemoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    creative_direction: str | None
    cinematic_tone: str | None = None
    color_palette: list[str]
    lighting_bible: str | None
    camera_language: str | None
    visual_references_summary: list[str] = Field(default_factory=list)
    recurring_objects: list[dict[str, Any]] = Field(default_factory=list)
    character_identities: list[dict[str, Any]] = Field(default_factory=list)
    environment_profiles: list[dict[str, Any]] = Field(default_factory=list)
    previous_decisions: list[dict[str, Any]] = Field(default_factory=list)
    continuity_rules: list[str]
    active_skills: list[str]
    aesthetic_approved: bool = False
    version: int
    created_at: datetime
    updated_at: datetime


class ProjectMemoryUpdate(BaseModel):
    creative_direction: str | None = None
    cinematic_tone: str | None = None
    color_palette: list[str] | None = None
    lighting_bible: str | None = None
    camera_language: str | None = None
    visual_references_summary: list[str] | None = None
    recurring_objects: list[dict[str, Any]] | None = None
    continuity_rules: list[str] | None = None
    active_skills: list[str] | None = None


class ProjectMemoryApproveRequest(BaseModel):
    approved: bool = True
    decision_note: str | None = None


class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    slug: str
    logline: str | None
    description: str | None
    genre: str | None
    visual_style: str
    aspect_ratio: str
    status: str
    version: int
    created_at: datetime
    updated_at: datetime


class ProjectDetailRead(ProjectRead):
    memory: ProjectMemoryRead | None = None
    scripts_count: int = 0
    scenes_count: int = 0
    approved_scenes_count: int = 0
    characters_count: int = 0
    environments_count: int = 0


class RevisionHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str | None
    entity_type: str
    entity_id: str
    action: str
    summary: str
    actor: str
    version: int
    snapshot: dict[str, Any]
    created_at: datetime
