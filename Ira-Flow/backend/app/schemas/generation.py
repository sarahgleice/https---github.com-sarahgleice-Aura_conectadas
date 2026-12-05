"""Schemas de provedores, preparação de jobs e assets gerados."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ProviderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    slug: str
    name: str
    category: str
    status: str
    is_enabled: bool
    base_url: str | None
    capabilities: dict[str, Any]
    pricing_notes: str | None
    documentation_url: str | None


class PrepareGenerationRequest(BaseModel):
    scene_id: str
    provider_slug: str = Field(default="openrouter-video")
    target_model: str = Field(default="pending-validation")
    aspect_ratio: str = Field(default="16:9")
    resolution: str = Field(default="720p")
    generate_audio: bool = False


class GenerationJobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    scene_id: str
    provider_id: str | None
    provider_slug: str
    target_model: str
    attempt_number: int
    status: str
    external_job_id: str | None
    request_payload: dict[str, Any]
    response_metadata: dict[str, Any] | None
    error_message: str | None
    created_at: datetime
    updated_at: datetime


class GeneratedAssetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    scene_id: str
    generation_job_id: str
    asset_type: str
    file_path: str
    mime_type: str
    duration_seconds: int | None
    resolution: str | None
    file_size_bytes: int | None
    is_selected: bool
    created_at: datetime
    updated_at: datetime
