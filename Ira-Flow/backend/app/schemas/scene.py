"""Schemas de Scene (Storyboard completo MVP 0.2, edição, reinterpretação e aprovação)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, computed_field

from app.schemas.bible import CharacterRead, EnvironmentRead, VisualReferenceRead


class SceneUpdate(BaseModel):
    scene_number: int | None = Field(default=None, ge=1)
    slugline: str | None = Field(default=None, max_length=220)
    title: str | None = Field(default=None, max_length=200)
    narrative_summary: str | None = None
    narrative_context: str | None = None
    original_script_excerpt: str | None = None
    location: str | None = Field(default=None, max_length=200)
    time_of_day: str | None = Field(default=None, max_length=80)
    emotional_tone: str | None = Field(default=None, max_length=120)
    shot_type: str | None = Field(default=None, max_length=60)
    framing: str | None = Field(default=None, max_length=160)
    lens: str | None = Field(default=None, max_length=80)
    camera_angle: str | None = Field(default=None, max_length=60)
    depth_of_field: str | None = Field(default=None, max_length=120)
    camera_movement: str | None = Field(default=None, max_length=80)
    composition: str | None = None
    character_blocking: str | None = None
    main_action: str | None = None
    secondary_actions: str | None = None
    lighting: str | None = None
    color_temperature: str | None = Field(default=None, max_length=100)
    color_palette: str | None = Field(default=None, max_length=240)
    atmosphere: str | None = None
    visual_description: str | None = None
    duration_seconds: int | None = Field(default=None, ge=2, le=15)
    transition_in: str | None = Field(default=None, max_length=60)
    transition_out: str | None = Field(default=None, max_length=60)
    continuity_notes: str | None = None
    director_notes: str | None = None
    character_ids: list[str] | None = None
    environment_ids: list[str] | None = None
    reference_ids: list[str] | None = None


class SceneApprovalRequest(BaseModel):
    action: str = Field(..., pattern="^(approve|reject|request_revision)$")
    director_notes: str | None = None


class SceneReinterpretRequest(BaseModel):
    director_guidance: str | None = Field(
        default=None,
        max_length=1000,
        description="Orientação opcional do diretor para nova interpretação cinematográfica.",
    )
    model_override: str | None = None


class SceneRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    script_id: str
    scene_number: int
    slugline: str
    title: str
    narrative_summary: str
    narrative_context: str = ""
    original_script_excerpt: str | None = None
    location: str = ""
    time_of_day: str = ""
    emotional_tone: str = ""
    shot_type: str
    framing: str = ""
    lens: str
    camera_angle: str
    depth_of_field: str = ""
    camera_movement: str
    composition: str = ""
    character_blocking: str
    main_action: str
    secondary_actions: str | None
    lighting: str
    color_temperature: str = ""
    color_palette: str = ""
    atmosphere: str
    visual_description: str = ""
    duration_seconds: int
    transition_in: str
    transition_out: str
    continuity_notes: str | None
    continuity_status: str
    continuity_warnings: list[str]
    confirmed_traits: list[str] = Field(default_factory=list)
    undefined_traits: list[str] = Field(default_factory=list)
    applied_skills: list[str]
    compiled_prompt: str | None
    negative_prompt: str | None
    structured_prompt: dict[str, Any] | None = None
    provider_payload_preview: dict[str, Any] | None
    approval_status: str
    director_notes: str | None
    version: int
    created_at: datetime
    updated_at: datetime
    characters: list[CharacterRead] = Field(default_factory=list)
    environments: list[EnvironmentRead] = Field(default_factory=list)
    references: list[VisualReferenceRead] = Field(default_factory=list)

    # Aliases canônicos do contrato Storyboard MVP 0.2
    @computed_field
    @property
    def scene_id(self) -> str:
        return self.id

    @computed_field
    @property
    def environment(self) -> EnvironmentRead | None:
        return self.environments[0] if self.environments else None

    @computed_field
    @property
    def action(self) -> str:
        return self.main_action

    @computed_field
    @property
    def estimated_duration(self) -> int:
        return self.duration_seconds

    @computed_field
    @property
    def generation_prompt(self) -> str | None:
        return self.compiled_prompt

    @computed_field
    @property
    def negative_constraints(self) -> str | None:
        return self.negative_prompt
