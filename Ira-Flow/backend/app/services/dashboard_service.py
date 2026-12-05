"""Serviço de agregação real de dados para a tela Visão Geral (Dashboard)."""

from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models.bible import Character, Environment
from app.models.generation import GeneratedAsset, GenerationJob
from app.models.project import Project, RevisionHistory
from app.models.scene import Scene
from app.models.script import Script
from app.schemas.project import ProjectRead, RevisionHistoryRead
from app.schemas.system import DashboardMetricsRead, DashboardRead


class DashboardService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.settings = settings

    def get_dashboard(self) -> DashboardRead:
        metrics = DashboardMetricsRead(
            projects_count=int(self.db.query(func.count(Project.id)).scalar() or 0),
            scripts_count=int(self.db.query(func.count(Script.id)).scalar() or 0),
            scenes_count=int(self.db.query(func.count(Scene.id)).scalar() or 0),
            approved_scenes_count=int(
                self.db.query(func.count(Scene.id))
                .filter(Scene.approval_status == "approved")
                .scalar()
                or 0
            ),
            characters_count=int(self.db.query(func.count(Character.id)).scalar() or 0),
            environments_count=int(self.db.query(func.count(Environment.id)).scalar() or 0),
            prepared_jobs_count=int(self.db.query(func.count(GenerationJob.id)).scalar() or 0),
            generated_assets_count=int(self.db.query(func.count(GeneratedAsset.id)).scalar() or 0),
        )

        recent_projects = (
            self.db.query(Project).order_by(Project.updated_at.desc()).limit(6).all()
        )
        recent_activities = (
            self.db.query(RevisionHistory)
            .order_by(RevisionHistory.created_at.desc())
            .limit(10)
            .all()
        )

        return DashboardRead(
            metrics=metrics,
            recent_projects=[ProjectRead.model_validate(p) for p in recent_projects],
            recent_activities=[RevisionHistoryRead.model_validate(a) for a in recent_activities],
            openrouter_configured=self.settings.is_openrouter_configured(),
            ffmpeg_available=self.settings.check_ffmpeg_available(),
        )
