"""Serviço de Storyboard: leitura, edição técnica completa, recompilação de prompt e aprovação."""

from __future__ import annotations

from sqlalchemy.orm import Session, selectinload

from app.agents.base import SkillLoader
from app.agents.prompt_engineer import PromptEngineerAgent
from app.core.config import get_settings
from app.core.exceptions import NotFoundError
from app.models.bible import Character, Environment, VisualReference
from app.models.project import Project
from app.models.scene import Scene
from app.schemas.scene import SceneApprovalRequest, SceneUpdate
from app.services.history_service import record_revision


class SceneService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.prompt_engineer = PromptEngineerAgent()

    def list_scenes(
        self, project_id: str | None = None, script_id: str | None = None
    ) -> list[Scene]:
        query = self.db.query(Scene).options(
            selectinload(Scene.characters),
            selectinload(Scene.environments),
            selectinload(Scene.references),
        )
        if project_id:
            query = query.filter(Scene.project_id == project_id)
        if script_id:
            query = query.filter(Scene.script_id == script_id)
        return query.order_by(Scene.scene_number.asc()).all()

    def get_scene(self, scene_id: str) -> Scene:
        scene = (
            self.db.query(Scene)
            .options(
                selectinload(Scene.characters),
                selectinload(Scene.environments),
                selectinload(Scene.references),
            )
            .filter(Scene.id == scene_id)
            .first()
        )
        if scene is None:
            raise NotFoundError(f"Cena '{scene_id}' não encontrada.")
        return scene

    def _compile_prompt_for_scene(self, scene: Scene) -> None:
        project = self.db.query(Project).filter(Project.id == scene.project_id).first()
        visual_style = project.visual_style if project else "Realismo cinematográfico 35mm"
        aspect_ratio = project.aspect_ratio if project else "16:9"
        skills = SkillLoader(get_settings().skills_dir).load_all()
        negative_constraints = SkillLoader.extract_negative_constraints(skills)

        chars = [
            {
                "name": c.name,
                "apparent_age": c.apparent_age,
                "physical_description": c.physical_description,
                "hair_description": c.hair_description,
                "wardrobe": c.wardrobe,
                "accessories": c.accessories,
            }
            for c in scene.characters
        ]
        envs = [
            {
                "name": e.name,
                "location_type": e.location_type,
                "description": e.description,
                "architecture_style": e.architecture_style,
                "key_props": e.key_props,
                "time_of_day": e.time_of_day,
                "weather_atmosphere": e.weather_atmosphere,
            }
            for e in scene.environments
        ]

        compiled = self.prompt_engineer.compile_scene_prompt(
            scene={
                "slugline": scene.slugline,
                "location": scene.location,
                "time_of_day": scene.time_of_day,
                "emotional_tone": scene.emotional_tone,
                "narrative_context": scene.narrative_context,
                "narrative_summary": scene.narrative_summary,
                "visual_description": scene.visual_description,
                "shot_type": scene.shot_type,
                "framing": scene.framing,
                "lens": scene.lens,
                "camera_angle": scene.camera_angle,
                "depth_of_field": scene.depth_of_field,
                "camera_movement": scene.camera_movement,
                "composition": scene.composition,
                "character_blocking": scene.character_blocking,
                "main_action": scene.main_action,
                "secondary_actions": scene.secondary_actions,
                "lighting": scene.lighting,
                "color_temperature": scene.color_temperature,
                "color_palette": scene.color_palette,
                "atmosphere": scene.atmosphere,
                "duration_seconds": scene.duration_seconds,
                "transition_in": scene.transition_in,
                "transition_out": scene.transition_out,
                "continuity_notes": scene.continuity_notes,
            },
            characters=chars,
            environments=envs,
            visual_style=visual_style,
            aspect_ratio=aspect_ratio,
            negative_constraints=negative_constraints,
        )
        scene.compiled_prompt = compiled["compiled_prompt"]
        scene.negative_prompt = compiled["negative_prompt"]
        scene.structured_prompt = compiled["structured_prompt"]
        scene.provider_payload_preview = compiled["provider_payload_preview"]

    def update_scene(self, scene_id: str, data: SceneUpdate) -> Scene:
        scene = self.get_scene(scene_id)
        changes = data.model_dump(exclude_unset=True)

        char_ids = changes.pop("character_ids", None)
        env_ids = changes.pop("environment_ids", None)
        ref_ids = changes.pop("reference_ids", None)

        for field, value in changes.items():
            setattr(scene, field, value)

        if char_ids is not None:
            scene.characters = (
                self.db.query(Character)
                .filter(Character.project_id == scene.project_id, Character.id.in_(char_ids))
                .all()
                if char_ids
                else []
            )
        if env_ids is not None:
            scene.environments = (
                self.db.query(Environment)
                .filter(Environment.project_id == scene.project_id, Environment.id.in_(env_ids))
                .all()
                if env_ids
                else []
            )
        if ref_ids is not None:
            scene.references = (
                self.db.query(VisualReference)
                .filter(
                    VisualReference.project_id == scene.project_id,
                    VisualReference.id.in_(ref_ids),
                )
                .all()
                if ref_ids
                else []
            )

        scene.version += 1
        if scene.approval_status == "approved":
            scene.approval_status = "pending_review"

        self._compile_prompt_for_scene(scene)

        record_revision(
            self.db,
            project_id=scene.project_id,
            entity_type="scene",
            entity_id=scene.id,
            action="updated",
            summary=f"Cena {scene.scene_number} ('{scene.title}') editada (v{scene.version}).",
            version=scene.version,
            snapshot={"updated_fields": list(changes.keys())},
        )
        self.db.commit()
        return self.get_scene(scene.id)

    def compile_prompt(self, scene_id: str) -> Scene:
        scene = self.get_scene(scene_id)
        self._compile_prompt_for_scene(scene)
        scene.version += 1

        record_revision(
            self.db,
            project_id=scene.project_id,
            entity_type="scene",
            entity_id=scene.id,
            action="prompt_compiled",
            summary=f"Prompt técnico da Cena {scene.scene_number} recompilado.",
            version=scene.version,
        )
        self.db.commit()
        return self.get_scene(scene.id)

    def set_approval(self, scene_id: str, req: SceneApprovalRequest) -> Scene:
        scene = self.get_scene(scene_id)
        if req.action == "approve":
            if not scene.compiled_prompt or not scene.structured_prompt:
                self._compile_prompt_for_scene(scene)
            scene.approval_status = "approved"
            summary = f"Cena {scene.scene_number} ('{scene.title}') aprovada no storyboard."
        elif req.action == "reject":
            scene.approval_status = "rejected"
            summary = f"Cena {scene.scene_number} ('{scene.title}') rejeitada pelo diretor."
        else:
            scene.approval_status = "needs_revision"
            summary = f"Cena {scene.scene_number} ('{scene.title}') marcada para revisão."

        if req.director_notes is not None:
            scene.director_notes = req.director_notes

        scene.version += 1
        record_revision(
            self.db,
            project_id=scene.project_id,
            entity_type="scene",
            entity_id=scene.id,
            action=req.action,
            summary=summary,
            version=scene.version,
            snapshot={"approval_status": scene.approval_status},
        )
        self.db.commit()
        return self.get_scene(scene.id)

    def delete_scene(self, scene_id: str) -> None:
        scene = self.get_scene(scene_id)
        self.db.delete(scene)
        self.db.commit()
