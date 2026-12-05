"""Rotas da Bíblia Visual: Personagens, Ambientes e Referências Visuais."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session
from app.schemas.bible import (
    CharacterCreate,
    CharacterRead,
    CharacterUpdate,
    EnvironmentCreate,
    EnvironmentRead,
    EnvironmentUpdate,
    VisualReferenceCreate,
    VisualReferenceRead,
)
from app.services.bible_service import BibleService

router = APIRouter(tags=["Bíblia Visual"])


# --- Characters ---
@router.get("/characters", response_model=list[CharacterRead])
def list_characters(
    project_id: str | None = None,
    db: Session = Depends(get_db_session),
) -> list[CharacterRead]:
    items = BibleService(db).list_characters(project_id=project_id)
    return [CharacterRead.model_validate(item) for item in items]


@router.post("/characters", response_model=CharacterRead, status_code=status.HTTP_201_CREATED)
def create_character(
    payload: CharacterCreate,
    db: Session = Depends(get_db_session),
) -> CharacterRead:
    return CharacterRead.model_validate(BibleService(db).create_character(payload))


@router.patch("/characters/{character_id}", response_model=CharacterRead)
def update_character(
    character_id: str,
    payload: CharacterUpdate,
    db: Session = Depends(get_db_session),
) -> CharacterRead:
    return CharacterRead.model_validate(BibleService(db).update_character(character_id, payload))


@router.delete("/characters/{character_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_character(character_id: str, db: Session = Depends(get_db_session)) -> None:
    BibleService(db).delete_character(character_id)


# --- Environments ---
@router.get("/environments", response_model=list[EnvironmentRead])
def list_environments(
    project_id: str | None = None,
    db: Session = Depends(get_db_session),
) -> list[EnvironmentRead]:
    items = BibleService(db).list_environments(project_id=project_id)
    return [EnvironmentRead.model_validate(item) for item in items]


@router.post("/environments", response_model=EnvironmentRead, status_code=status.HTTP_201_CREATED)
def create_environment(
    payload: EnvironmentCreate,
    db: Session = Depends(get_db_session),
) -> EnvironmentRead:
    return EnvironmentRead.model_validate(BibleService(db).create_environment(payload))


@router.patch("/environments/{environment_id}", response_model=EnvironmentRead)
def update_environment(
    environment_id: str,
    payload: EnvironmentUpdate,
    db: Session = Depends(get_db_session),
) -> EnvironmentRead:
    return EnvironmentRead.model_validate(
        BibleService(db).update_environment(environment_id, payload)
    )


@router.delete("/environments/{environment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_environment(environment_id: str, db: Session = Depends(get_db_session)) -> None:
    BibleService(db).delete_environment(environment_id)


# --- Visual References ---
@router.get("/references", response_model=list[VisualReferenceRead])
def list_references(
    project_id: str | None = None,
    db: Session = Depends(get_db_session),
) -> list[VisualReferenceRead]:
    items = BibleService(db).list_references(project_id=project_id)
    return [VisualReferenceRead.model_validate(item) for item in items]


@router.post("/references", response_model=VisualReferenceRead, status_code=status.HTTP_201_CREATED)
def create_reference(
    payload: VisualReferenceCreate,
    db: Session = Depends(get_db_session),
) -> VisualReferenceRead:
    return VisualReferenceRead.model_validate(BibleService(db).create_reference(payload))


@router.delete("/references/{reference_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reference(reference_id: str, db: Session = Depends(get_db_session)) -> None:
    BibleService(db).delete_reference(reference_id)
