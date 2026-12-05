"""Rotas CRUD de Projetos, Memória Visual v1 e Histórico de Revisões."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, get_storage_service
from app.core.storage import LocalStorageService
from app.schemas.project import (
    ProjectCreate,
    ProjectDetailRead,
    ProjectMemoryApproveRequest,
    ProjectMemoryRead,
    ProjectMemoryUpdate,
    ProjectRead,
    ProjectUpdate,
    RevisionHistoryRead,
)
from app.services.project_service import ProjectService

router = APIRouter(prefix="/projects", tags=["Projetos"])


@router.get("", response_model=list[ProjectRead])
def list_projects(
    db: Session = Depends(get_db_session),
    storage: LocalStorageService = Depends(get_storage_service),
) -> list[ProjectRead]:
    return [ProjectRead.model_validate(p) for p in ProjectService(db, storage).list_projects()]


@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db_session),
    storage: LocalStorageService = Depends(get_storage_service),
) -> ProjectRead:
    project = ProjectService(db, storage).create_project(payload)
    return ProjectRead.model_validate(project)


@router.get("/{project_id}", response_model=ProjectDetailRead)
def get_project(
    project_id: str,
    db: Session = Depends(get_db_session),
    storage: LocalStorageService = Depends(get_storage_service),
) -> ProjectDetailRead:
    return ProjectService(db, storage).get_project_detail(project_id)


@router.patch("/{project_id}", response_model=ProjectRead)
def update_project(
    project_id: str,
    payload: ProjectUpdate,
    db: Session = Depends(get_db_session),
    storage: LocalStorageService = Depends(get_storage_service),
) -> ProjectRead:
    project = ProjectService(db, storage).update_project(project_id, payload)
    return ProjectRead.model_validate(project)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: str,
    db: Session = Depends(get_db_session),
    storage: LocalStorageService = Depends(get_storage_service),
) -> None:
    ProjectService(db, storage).delete_project(project_id)


@router.get("/{project_id}/memory", response_model=ProjectMemoryRead)
def get_project_memory(
    project_id: str,
    db: Session = Depends(get_db_session),
    storage: LocalStorageService = Depends(get_storage_service),
) -> ProjectMemoryRead:
    memory = ProjectService(db, storage).get_memory(project_id)
    return ProjectMemoryRead.model_validate(memory)


@router.patch("/{project_id}/memory", response_model=ProjectMemoryRead)
def update_project_memory(
    project_id: str,
    payload: ProjectMemoryUpdate,
    db: Session = Depends(get_db_session),
    storage: LocalStorageService = Depends(get_storage_service),
) -> ProjectMemoryRead:
    memory = ProjectService(db, storage).update_memory(project_id, payload)
    return ProjectMemoryRead.model_validate(memory)


@router.post("/{project_id}/memory/approve", response_model=ProjectMemoryRead)
def approve_project_memory(
    project_id: str,
    payload: ProjectMemoryApproveRequest,
    db: Session = Depends(get_db_session),
    storage: LocalStorageService = Depends(get_storage_service),
) -> ProjectMemoryRead:
    memory = ProjectService(db, storage).approve_memory(project_id, payload)
    return ProjectMemoryRead.model_validate(memory)


@router.get("/{project_id}/history", response_model=list[RevisionHistoryRead])
def list_project_history(
    project_id: str,
    limit: int = 50,
    db: Session = Depends(get_db_session),
    storage: LocalStorageService = Depends(get_storage_service),
) -> list[RevisionHistoryRead]:
    entries = ProjectService(db, storage).list_history(project_id, limit=limit)
    return [RevisionHistoryRead.model_validate(e) for e in entries]
