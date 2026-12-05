"""Schemas de Character Bible, Environment Bible e VisualReference."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CharacterCreate(BaseModel):
    project_id: str
    name: str = Field(..., min_length=1, max_length=140)
    role: str | None = Field(default=None, max_length=120)
    apparent_age: str | None = Field(default=None, max_length=60)
    physical_description: str = ""
    hair_description: str | None = None
    wardrobe: str | None = None
    accessories: str | None = None
    personality_notes: str | None = None
    continuity_rules: str | None = None
    is_approved: bool = False


class CharacterUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=140)
    role: str | None = Field(default=None, max_length=120)
    apparent_age: str | None = Field(default=None, max_length=60)
    physical_description: str | None = None
    hair_description: str | None = None
    wardrobe: str | None = None
    accessories: str | None = None
    personality_notes: str | None = None
    continuity_rules: str | None = None
    is_approved: bool | None = None


class CharacterRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    name: str
    role: str | None
    apparent_age: str | None
    physical_description: str
    hair_description: str | None
    wardrobe: str | None
    accessories: str | None
    personality_notes: str | None
    continuity_rules: str | None
    is_approved: bool
    version: int
    created_at: datetime
    updated_at: datetime


class EnvironmentCreate(BaseModel):
    project_id: str
    name: str = Field(..., min_length=1, max_length=160)
    location_type: str = Field(default="INT", max_length=40)
    description: str = ""
    architecture_style: str | None = None
    key_props: str | None = None
    lighting_notes: str | None = None
    time_of_day: str | None = Field(default=None, max_length=80)
    weather_atmosphere: str | None = Field(default=None, max_length=140)
    color_palette: str | None = Field(default=None, max_length=200)
    continuity_rules: str | None = None
    is_approved: bool = False


class EnvironmentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=160)
    location_type: str | None = Field(default=None, max_length=40)
    description: str | None = None
    architecture_style: str | None = None
    key_props: str | None = None
    lighting_notes: str | None = None
    time_of_day: str | None = Field(default=None, max_length=80)
    weather_atmosphere: str | None = Field(default=None, max_length=140)
    color_palette: str | None = Field(default=None, max_length=200)
    continuity_rules: str | None = None
    is_approved: bool | None = None


class EnvironmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    name: str
    location_type: str
    description: str
    architecture_style: str | None
    key_props: str | None
    lighting_notes: str | None
    time_of_day: str | None
    weather_atmosphere: str | None
    color_palette: str | None
    continuity_rules: str | None
    is_approved: bool
    version: int
    created_at: datetime
    updated_at: datetime


class VisualReferenceCreate(BaseModel):
    project_id: str
    character_id: str | None = None
    environment_id: str | None = None
    title: str = Field(..., min_length=1, max_length=160)
    reference_type: str = Field(default="character", max_length=50)
    file_path: str | None = None
    description: str = ""
    is_source_of_truth: bool = True


class VisualReferenceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    character_id: str | None
    environment_id: str | None
    title: str
    reference_type: str
    file_path: str | None
    description: str
    is_source_of_truth: bool
    approved_at: str | None
    created_at: datetime
    updated_at: datetime
