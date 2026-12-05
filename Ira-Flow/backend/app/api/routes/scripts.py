"""Rotas de Roteiros, disparo síncrono/assíncrono e acompanhamento de progresso dos agentes."""

from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_app_settings, get_db_session
from app.core.config import Settings
from app.core.exceptions import NotFoundError
from app.schemas.script import (
    AnalysisRunRead,
    ScriptAnalyzeRequest,
    ScriptAnalyzeResponse,
    ScriptCreate,
    ScriptRead,
    ScriptUpdate,
)
from app.services.planning_service import PlanningService
from app.services.script_service import ScriptService

router = APIRouter(prefix="/scripts", tags=["Roteiros"])


@router.get("", response_model=list[ScriptRead])
def list_scripts(
    project_id: str | None = None,
    db: Session = Depends(get_db_session),
) -> list[ScriptRead]:
    scripts = ScriptService(db).list_scripts(project_id=project_id)
    return [ScriptRead.model_validate(s) for s in scripts]


@router.post("", response_model=ScriptRead, status_code=status.HTTP_201_CREATED)
def create_script(
    payload: ScriptCreate,
    db: Session = Depends(get_db_session),
) -> ScriptRead:
    script = ScriptService(db).create_script(payload)
    return ScriptRead.model_validate(script)


@router.get("/runs/{run_id}", response_model=AnalysisRunRead)
def get_analysis_run(
    run_id: str,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_app_settings),
) -> AnalysisRunRead:
    run = PlanningService(db, settings).get_run(run_id)
    return AnalysisRunRead.model_validate(run)


@router.get("/{script_id}", response_model=ScriptRead)
def get_script(
    script_id: str,
    db: Session = Depends(get_db_session),
) -> ScriptRead:
    return ScriptRead.model_validate(ScriptService(db).get_script(script_id))


@router.patch("/{script_id}", response_model=ScriptRead)
def update_script(
    script_id: str,
    payload: ScriptUpdate,
    db: Session = Depends(get_db_session),
) -> ScriptRead:
    return ScriptRead.model_validate(ScriptService(db).update_script(script_id, payload))


@router.delete("/{script_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_script(
    script_id: str,
    db: Session = Depends(get_db_session),
) -> None:
    ScriptService(db).delete_script(script_id)


@router.post("/{script_id}/analyze", response_model=ScriptAnalyzeResponse)
async def analyze_script(
    script_id: str,
    payload: ScriptAnalyzeRequest | None = None,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_app_settings),
) -> ScriptAnalyzeResponse:
    req = payload or ScriptAnalyzeRequest()
    return await PlanningService(db, settings).analyze_script(script_id, req)


@router.post(
    "/{script_id}/analyze-async",
    response_model=AnalysisRunRead,
    status_code=status.HTTP_202_ACCEPTED,
)
def analyze_script_async(
    script_id: str,
    background_tasks: BackgroundTasks,
    payload: ScriptAnalyzeRequest | None = None,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_app_settings),
) -> AnalysisRunRead:
    req = payload or ScriptAnalyzeRequest()
    service = PlanningService(db, settings)
    run = service.create_queued_run(script_id, req)
    background_tasks.add_task(
        PlanningService.execute_run_in_background,
        run.id,
        script_id,
        req,
        settings,
    )
    return AnalysisRunRead.model_validate(run)


@router.get("/{script_id}/runs/latest", response_model=AnalysisRunRead)
def get_latest_run_for_script(
    script_id: str,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_app_settings),
) -> AnalysisRunRead:
    run = PlanningService(db, settings).get_latest_run_for_script(script_id)
    if run is None:
        raise NotFoundError(f"Nenhuma análise registrada para o roteiro '{script_id}'.")
    return AnalysisRunRead.model_validate(run)
