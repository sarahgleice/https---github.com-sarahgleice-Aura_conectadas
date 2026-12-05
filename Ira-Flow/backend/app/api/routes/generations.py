"""Rotas de Provedores, Preparação de Gerações e Biblioteca de Assets."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_app_settings, get_db_session
from app.core.config import Settings
from app.schemas.generation import (
    GeneratedAssetRead,
    GenerationJobRead,
    PrepareGenerationRequest,
    ProviderRead,
)
from app.services.generation_service import GenerationService

router = APIRouter(tags=["Gerações & Biblioteca"])


@router.get("/providers", response_model=list[ProviderRead])
def list_providers(
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_app_settings),
) -> list[ProviderRead]:
    providers = GenerationService(db, settings).list_providers()
    return [ProviderRead.model_validate(p) for p in providers]


@router.get("/generations", response_model=list[GenerationJobRead])
def list_generation_jobs(
    project_id: str | None = None,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_app_settings),
) -> list[GenerationJobRead]:
    jobs = GenerationService(db, settings).list_jobs(project_id=project_id)
    return [GenerationJobRead.model_validate(j) for j in jobs]


@router.post(
    "/generations/prepare",
    response_model=GenerationJobRead,
    status_code=status.HTTP_201_CREATED,
)
def prepare_generation_job(
    payload: PrepareGenerationRequest,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_app_settings),
) -> GenerationJobRead:
    job = GenerationService(db, settings).prepare_job(payload)
    return GenerationJobRead.model_validate(job)


@router.get("/library/assets", response_model=list[GeneratedAssetRead])
def list_library_assets(
    project_id: str | None = None,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_app_settings),
) -> list[GeneratedAssetRead]:
    assets = GenerationService(db, settings).list_assets(project_id=project_id)
    return [GeneratedAssetRead.model_validate(a) for a in assets]
