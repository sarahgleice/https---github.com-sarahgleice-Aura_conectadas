"""Schemas de Script, AnalysisRun (progresso em tempo real) e resposta da análise."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ScriptCreate(BaseModel):
    project_id: str
    title: str = Field(..., min_length=2, max_length=200)
    language: str = Field(default="pt-BR", max_length=20)
    raw_content: str = Field(..., min_length=20)


class ScriptUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    language: str | None = Field(default=None, max_length=20)
    raw_content: str | None = Field(default=None, min_length=20)


class ScriptRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    title: str
    version: int
    language: str
    raw_content: str
    status: str
    analysis_summary: dict[str, Any] | None
    model_used: str | None
    last_error: str | None
    created_at: datetime
    updated_at: datetime


class ScriptAnalyzeRequest(BaseModel):
    model_override: str | None = Field(
        default=None,
        description="Modelo OpenRouter opcional para substituir OPENROUTER_DEFAULT_MODEL.",
    )
    replace_existing_scenes: bool = Field(
        default=True,
        description="Substitui cenas anteriores deste roteiro antes de gravar o novo planejamento.",
    )


class AnalysisStageRead(BaseModel):
    stage: str
    agent: str
    label: str
    status: str
    model: str | None = None
    tokens: int = 0
    latency_ms: float | None = None
    summary: str | None = None


class AnalysisRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    script_id: str
    status: str
    current_stage: str
    current_agent: str
    progress_percent: int
    stages: list[AnalysisStageRead] = Field(default_factory=list)
    model_requested: str | None = None
    model_used: str | None = None
    total_tokens: int = 0
    error_code: str | None = None
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime


class ScriptAnalyzeResponse(BaseModel):
    script: ScriptRead
    analysis_run_id: str | None = None
    model_used: str
    total_tokens: int = 0
    scenes_created: int
    characters_synced: int
    environments_synced: int
    important_objects: list[dict[str, Any]] = Field(default_factory=list)
    creative_direction: str | None = None
    stages: list[AnalysisStageRead] = Field(default_factory=list)
    agents_executed: list[str]
    skills_applied: list[str]
    warnings: list[str] = Field(default_factory=list)
