"""Rotas de sistema, saúde, catálogo de modelos, dashboard, skills e catálogo de agentes."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agents.base import SkillLoader
from app.agents.orchestrator import get_agent_catalog
from app.api.deps import get_app_settings, get_db_session
from app.core.config import Settings
from app.providers.llm_base import ModelConfigRegistry
from app.providers.openrouter_llm import OpenRouterLLMProvider
from app.schemas.system import (
    AgentInfoRead,
    DashboardRead,
    HealthRead,
    ModelsCatalogRead,
    SkillInfoRead,
    SystemStatusRead,
)
from app.services.dashboard_service import DashboardService

router = APIRouter(tags=["Sistema"])


@router.get("/health", response_model=HealthRead)
def health_check(settings: Settings = Depends(get_app_settings)) -> HealthRead:
    return HealthRead(
        status="ok",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
    )


@router.get("/system/status", response_model=SystemStatusRead)
def system_status(settings: Settings = Depends(get_app_settings)) -> SystemStatusRead:
    skills = SkillLoader(settings.skills_dir).load_all()
    db_url = settings.resolved_database_url()
    dialect = "sqlite" if db_url.startswith("sqlite") else "postgresql"
    registry = ModelConfigRegistry(
        settings.OPENROUTER_DEFAULT_MODEL,
        role_models=settings.role_model_overrides(),
    )
    return SystemStatusRead(
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        database_dialect=dialect,
        storage_path=str(settings.resolved_storage_path()),
        openrouter_configured=settings.is_openrouter_configured(),
        openrouter_base_url=settings.OPENROUTER_BASE_URL,
        openrouter_default_model=settings.OPENROUTER_DEFAULT_MODEL,
        openrouter_timeout_seconds=settings.OPENROUTER_TIMEOUT_SECONDS,
        openrouter_max_retries=settings.OPENROUTER_MAX_RETRIES,
        role_models=registry.as_dict(),
        ffmpeg_available=settings.check_ffmpeg_available(),
        skills_loaded=len(skills),
        video_generation_mode="preparation_only_mvp_01",
    )


@router.get("/models", response_model=ModelsCatalogRead)
async def list_models(settings: Settings = Depends(get_app_settings)) -> ModelsCatalogRead:
    registry = ModelConfigRegistry(
        settings.OPENROUTER_DEFAULT_MODEL,
        role_models=settings.role_model_overrides(),
    )
    available = await OpenRouterLLMProvider(settings).list_available_models(limit=40)
    return ModelsCatalogRead(
        openrouter_configured=settings.is_openrouter_configured(),
        default_model=settings.OPENROUTER_DEFAULT_MODEL,
        role_models=registry.as_dict(),
        available_models=available,
    )


@router.get("/dashboard", response_model=DashboardRead)
def get_dashboard(
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_app_settings),
) -> DashboardRead:
    return DashboardService(db, settings).get_dashboard()


@router.get("/skills", response_model=list[SkillInfoRead])
def list_skills(settings: Settings = Depends(get_app_settings)) -> list[SkillInfoRead]:
    skills = SkillLoader(settings.skills_dir).load_all()
    return [
        SkillInfoRead(
            slug=s.slug,
            name=s.name,
            version=s.version,
            description=s.description,
            file_path=s.file_path,
            content=s.content,
        )
        for s in skills.values()
    ]


@router.get("/agents", response_model=list[AgentInfoRead])
def list_agents() -> list[AgentInfoRead]:
    return [AgentInfoRead(**item) for item in get_agent_catalog()]
