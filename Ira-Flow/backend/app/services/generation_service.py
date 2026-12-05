"""Serviço de preparação de gerações audiovisuais e catálogo de biblioteca."""

from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.agents.production_manager import ProductionManagerAgent
from app.core.config import Settings
from app.core.exceptions import NotFoundError
from app.models.generation import GeneratedAsset, GenerationJob, Provider
from app.models.scene import Scene
from app.providers.registry import get_video_provider
from app.schemas.generation import PrepareGenerationRequest
from app.services.history_service import record_revision


class GenerationService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.settings = settings
        self.production_manager = ProductionManagerAgent()

    def list_providers(self) -> list[Provider]:
        return self.db.query(Provider).order_by(Provider.category.asc(), Provider.name.asc()).all()

    def list_jobs(self, project_id: str | None = None) -> list[GenerationJob]:
        query = self.db.query(GenerationJob)
        if project_id:
            query = query.filter(GenerationJob.project_id == project_id)
        return query.order_by(GenerationJob.created_at.desc()).all()

    def prepare_job(self, req: PrepareGenerationRequest) -> GenerationJob:
        scene = self.db.query(Scene).filter(Scene.id == req.scene_id).first()
        if scene is None:
            raise NotFoundError(f"Cena '{req.scene_id}' não encontrada.")

        provider_row = (
            self.db.query(Provider).filter(Provider.slug == req.provider_slug).first()
        )
        video_provider = get_video_provider(req.provider_slug, self.settings)

        ref_paths = [r.file_path for r in scene.references if r.file_path]
        payload = self.production_manager.prepare_job_payload(
            scene_approval_status=scene.approval_status,
            compiled_prompt=scene.compiled_prompt,
            negative_prompt=scene.negative_prompt,
            duration_seconds=scene.duration_seconds,
            target_model=req.target_model,
            aspect_ratio=req.aspect_ratio,
            resolution=req.resolution,
            generate_audio=req.generate_audio,
            video_provider=video_provider,
            reference_paths=ref_paths,
        )

        last_attempt = (
            self.db.query(func.max(GenerationJob.attempt_number))
            .filter(GenerationJob.scene_id == scene.id)
            .scalar()
            or 0
        )

        job = GenerationJob(
            project_id=scene.project_id,
            scene_id=scene.id,
            provider_id=provider_row.id if provider_row else None,
            provider_slug=req.provider_slug,
            target_model=req.target_model,
            attempt_number=int(last_attempt) + 1,
            status="awaiting_provider",
            request_payload=payload,
            response_metadata={
                "note": "Job preparado e validado no MVP 0.1. Execução real aguarda ativação do provedor de vídeo.",
            },
        )
        self.db.add(job)
        self.db.flush()

        record_revision(
            self.db,
            project_id=scene.project_id,
            entity_type="generation_job",
            entity_id=job.id,
            action="prepared",
            summary=f"Job #{job.attempt_number} preparado para Cena {scene.scene_number} ({req.provider_slug}).",
            version=job.attempt_number,
            snapshot={"target_model": req.target_model, "status": job.status},
        )
        self.db.commit()
        self.db.refresh(job)
        return job

    def list_assets(self, project_id: str | None = None) -> list[GeneratedAsset]:
        query = self.db.query(GeneratedAsset)
        if project_id:
            query = query.filter(GeneratedAsset.project_id == project_id)
        return query.order_by(GeneratedAsset.created_at.desc()).all()
