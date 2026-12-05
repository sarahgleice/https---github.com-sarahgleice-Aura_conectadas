"""Rotas de Storyboard: cenas, edição técnica, reinterpretação com IA e aprovação."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_app_settings, get_db_session
from app.core.config import Settings
from app.schemas.scene import (
    SceneApprovalRequest,
    SceneRead,
    SceneReinterpretRequest,
    SceneUpdate,
)
from app.services.planning_service import PlanningService
from app.services.scene_service import SceneService

router = APIRouter(prefix="/scenes", tags=["Storyboard & Cenas"])


@router.get("", response_model=list[SceneRead])
def list_scenes(
    project_id: str | None = None,
    script_id: str | None = None,
    db: Session = Depends(get_db_session),
) -> list[SceneRead]:
    scenes = SceneService(db).list_scenes(project_id=project_id, script_id=script_id)
    return [SceneRead.model_validate(s) for s in scenes]


@router.get("/{scene_id}", response_model=SceneRead)
def get_scene(scene_id: str, db: Session = Depends(get_db_session)) -> SceneRead:
    return SceneRead.model_validate(SceneService(db).get_scene(scene_id))


@router.patch("/{scene_id}", response_model=SceneRead)
def update_scene(
    scene_id: str,
    payload: SceneUpdate,
    db: Session = Depends(get_db_session),
) -> SceneRead:
    return SceneRead.model_validate(SceneService(db).update_scene(scene_id, payload))


@router.post("/{scene_id}/compile-prompt", response_model=SceneRead)
def compile_scene_prompt(scene_id: str, db: Session = Depends(get_db_session)) -> SceneRead:
    return SceneRead.model_validate(SceneService(db).compile_prompt(scene_id))


@router.post("/{scene_id}/reinterpret", response_model=SceneRead)
async def reinterpret_scene(
    scene_id: str,
    payload: SceneReinterpretRequest | None = None,
    db: Session = Depends(get_db_session),
    settings: Settings = Depends(get_app_settings),
) -> SceneRead:
    req = payload or SceneReinterpretRequest()
    return await PlanningService(db, settings).reinterpret_scene(scene_id, req)


@router.post("/{scene_id}/approve", response_model=SceneRead)
def approve_or_revise_scene(
    scene_id: str,
    payload: SceneApprovalRequest,
    db: Session = Depends(get_db_session),
) -> SceneRead:
    return SceneRead.model_validate(SceneService(db).set_approval(scene_id, payload))


@router.delete("/{scene_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scene(scene_id: str, db: Session = Depends(get_db_session)) -> None:
    SceneService(db).delete_scene(scene_id)
