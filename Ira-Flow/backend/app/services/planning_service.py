"""Serviço de planejamento cinematográfico: orquestra os 6 agentes, AnalysisRun e Memória Visual v1."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from app.agents.base import AgentContext, SkillLoader
from app.agents.cinematographer import CinematographerAgent
from app.agents.orchestrator import ProductionPipelineOrchestrator
from app.agents.prompt_engineer import PromptEngineerAgent
from app.agents.visual_supervisor import VisualSupervisorAgent
from app.core.config import Settings
from app.core.exceptions import ConfigurationError, NotFoundError, ProviderError
from app.database.session import SessionLocal
from app.models.bible import Character, Environment
from app.models.project import AnalysisRun, Project, ProjectMemory
from app.models.scene import Scene
from app.models.script import Script
from app.providers.llm_base import LLMProvider, ModelConfigRegistry
from app.providers.openrouter_llm import OpenRouterLLMProvider
from app.schemas.scene import SceneRead, SceneReinterpretRequest
from app.schemas.script import (
    AnalysisRunRead,
    AnalysisStageRead,
    ScriptAnalyzeRequest,
    ScriptAnalyzeResponse,
    ScriptRead,
)
from app.services.history_service import record_revision
from app.services.scene_service import SceneService


class PlanningService:
    def __init__(
        self,
        db: Session,
        settings: Settings,
        llm_provider: LLMProvider | None = None,
    ) -> None:
        self.db = db
        self.settings = settings
        self.llm_provider = llm_provider or OpenRouterLLMProvider(settings)
        self.model_registry = ModelConfigRegistry(
            settings.OPENROUTER_DEFAULT_MODEL,
            role_models=settings.role_model_overrides(),
        )
        self.skill_loader = SkillLoader(settings.skills_dir)

    def _serialize_character(self, c: Character) -> dict[str, Any]:
        return {
            "id": c.id,
            "name": c.name,
            "role": c.role,
            "apparent_age": c.apparent_age,
            "physical_description": c.physical_description,
            "hair_description": c.hair_description,
            "wardrobe": c.wardrobe,
            "accessories": c.accessories,
            "personality_notes": c.personality_notes,
            "is_approved": c.is_approved,
        }

    def _serialize_environment(self, e: Environment) -> dict[str, Any]:
        return {
            "id": e.id,
            "name": e.name,
            "location_type": e.location_type,
            "description": e.description,
            "architecture_style": e.architecture_style,
            "key_props": e.key_props,
            "lighting_notes": e.lighting_notes,
            "time_of_day": e.time_of_day,
            "weather_atmosphere": e.weather_atmosphere,
            "color_palette": e.color_palette,
            "is_approved": e.is_approved,
        }

    def _serialize_memory(self, memory: ProjectMemory | None) -> dict[str, Any]:
        if memory is None:
            return {}
        return {
            "creative_direction": memory.creative_direction,
            "cinematic_tone": memory.cinematic_tone,
            "color_palette": memory.color_palette,
            "lighting_bible": memory.lighting_bible,
            "camera_language": memory.camera_language,
            "aesthetic_approved": memory.aesthetic_approved,
        }

    def create_queued_run(
        self, script_id: str, request: ScriptAnalyzeRequest
    ) -> AnalysisRun:
        script = self.db.query(Script).filter(Script.id == script_id).first()
        if script is None:
            raise NotFoundError(f"Roteiro '{script_id}' não encontrado.")

        if not self.settings.is_openrouter_configured():
            script.status = "failed"
            script.last_error = (
                "OPENROUTER_API_KEY não está configurada. Defina a chave no arquivo `.env` na raiz de `Ira-Flow/`."
            )
            self.db.commit()
            raise ConfigurationError(
                script.last_error,
                code="OPENROUTER_NOT_CONFIGURED",
            )

        run = AnalysisRun(
            project_id=script.project_id,
            script_id=script.id,
            status="queued",
            current_stage="script_analyst",
            current_agent="Script Analyst",
            progress_percent=0,
            stages=ProductionPipelineOrchestrator.initial_stage_records(),
            model_requested=request.model_override or self.settings.OPENROUTER_DEFAULT_MODEL,
        )
        script.status = "analyzing"
        script.last_error = None
        self.db.add(run)
        self.db.commit()
        self.db.refresh(run)
        return run

    def get_run(self, run_id: str) -> AnalysisRun:
        run = self.db.query(AnalysisRun).filter(AnalysisRun.id == run_id).first()
        if run is None:
            raise NotFoundError(f"Execução de análise '{run_id}' não encontrada.")
        return run

    def get_latest_run_for_script(self, script_id: str) -> AnalysisRun | None:
        return (
            self.db.query(AnalysisRun)
            .filter(AnalysisRun.script_id == script_id)
            .order_by(AnalysisRun.created_at.desc())
            .first()
        )

    @staticmethod
    async def execute_run_in_background(
        run_id: str,
        script_id: str,
        request: ScriptAnalyzeRequest,
        settings: Settings,
    ) -> None:
        db = SessionLocal()
        try:
            service = PlanningService(db, settings)
            await service.analyze_script(script_id, request, existing_run_id=run_id)
        except Exception:
            # Estado de erro já persistido em AnalysisRun e Script dentro de analyze_script
            pass
        finally:
            db.close()

    async def analyze_script(
        self,
        script_id: str,
        request: ScriptAnalyzeRequest,
        *,
        existing_run_id: str | None = None,
    ) -> ScriptAnalyzeResponse:
        script = self.db.query(Script).filter(Script.id == script_id).first()
        if script is None:
            raise NotFoundError(f"Roteiro '{script_id}' não encontrado.")

        project = self.db.query(Project).filter(Project.id == script.project_id).first()
        if project is None:
            raise NotFoundError(f"Projeto '{script.project_id}' não encontrado.")

        existing_chars = (
            self.db.query(Character).filter(Character.project_id == project.id).all()
        )
        existing_envs = (
            self.db.query(Environment).filter(Environment.project_id == project.id).all()
        )
        memory = (
            self.db.query(ProjectMemory)
            .filter(ProjectMemory.project_id == project.id)
            .first()
        )

        if existing_run_id:
            run = self.get_run(existing_run_id)
            run.status = "running"
        else:
            run = AnalysisRun(
                project_id=project.id,
                script_id=script.id,
                status="running",
                current_stage="script_analyst",
                current_agent="Script Analyst",
                progress_percent=0,
                stages=ProductionPipelineOrchestrator.initial_stage_records(),
                model_requested=request.model_override or self.settings.OPENROUTER_DEFAULT_MODEL,
            )
            self.db.add(run)

        script.status = "analyzing"
        script.last_error = None
        self.db.commit()
        self.db.refresh(run)

        async def _on_stage_update(progress: dict[str, Any]) -> None:
            run.current_stage = progress["current_stage"]
            run.current_agent = progress["current_agent"]
            run.progress_percent = progress["progress_percent"]
            run.stages = progress["stages"]
            run.total_tokens = progress["total_tokens"]
            if progress.get("model_used"):
                run.model_used = progress["model_used"]
            self.db.commit()

        orchestrator = ProductionPipelineOrchestrator(
            llm_provider=self.llm_provider,
            model_registry=self.model_registry,
            skill_loader=self.skill_loader,
        )

        try:
            result = await orchestrator.analyze_and_plan(
                project_id=project.id,
                project_title=project.title,
                visual_style=project.visual_style,
                aspect_ratio=project.aspect_ratio,
                raw_script=script.raw_content,
                language=script.language,
                existing_characters=[self._serialize_character(c) for c in existing_chars],
                existing_environments=[self._serialize_environment(e) for e in existing_envs],
                existing_memory=self._serialize_memory(memory),
                model_override=request.model_override,
                on_stage_update=_on_stage_update,
            )
        except (ConfigurationError, ProviderError) as exc:
            script.status = "failed"
            script.last_error = exc.message
            run.status = "failed"
            run.error_code = exc.code
            run.error_message = exc.message
            self.db.commit()
            raise
        except Exception as exc:
            script.status = "failed"
            script.last_error = f"Erro inesperado durante análise: {exc}"
            run.status = "failed"
            run.error_code = "INTERNAL_PIPELINE_ERROR"
            run.error_message = script.last_error
            self.db.commit()
            raise

        analysis = result["analysis"]

        # 1. Sincronizar Character Bible (NUNCA sobrescrever personagens já aprovados!)
        char_map: dict[str, Character] = {c.name.strip().lower(): c for c in existing_chars}
        characters_synced = 0
        for char_spec in analysis.get("characters", []):
            key = char_spec["name"].strip().lower()
            existing = char_map.get(key)
            if existing is None:
                new_char = Character(
                    project_id=project.id,
                    name=char_spec["name"].strip(),
                    role=char_spec.get("role"),
                    apparent_age=char_spec.get("apparent_age"),
                    physical_description=char_spec.get("physical_description", ""),
                    hair_description=char_spec.get("hair_description"),
                    wardrobe=char_spec.get("wardrobe"),
                    accessories=char_spec.get("accessories"),
                    personality_notes=char_spec.get("personality_notes"),
                    is_approved=False,
                    version=1,
                )
                self.db.add(new_char)
                self.db.flush()
                char_map[key] = new_char
                characters_synced += 1
            elif not existing.is_approved:
                if char_spec.get("physical_description"):
                    existing.physical_description = char_spec["physical_description"]
                if char_spec.get("wardrobe") and not existing.wardrobe:
                    existing.wardrobe = char_spec["wardrobe"]
                if char_spec.get("hair_description") and not existing.hair_description:
                    existing.hair_description = char_spec["hair_description"]
                if char_spec.get("accessories") and not existing.accessories:
                    existing.accessories = char_spec["accessories"]
                characters_synced += 1

        # 2. Sincronizar Environment Bible (NUNCA sobrescrever ambientes já aprovados!)
        env_map: dict[str, Environment] = {e.name.strip().lower(): e for e in existing_envs}
        environments_synced = 0
        for env_spec in analysis.get("environments", []):
            key = env_spec["name"].strip().lower()
            existing_env = env_map.get(key)
            if existing_env is None:
                new_env = Environment(
                    project_id=project.id,
                    name=env_spec["name"].strip(),
                    location_type=env_spec.get("location_type", "INT"),
                    description=env_spec.get("description", ""),
                    architecture_style=env_spec.get("architecture_style"),
                    key_props=env_spec.get("key_props"),
                    lighting_notes=env_spec.get("lighting_notes"),
                    time_of_day=env_spec.get("time_of_day"),
                    weather_atmosphere=env_spec.get("weather_atmosphere"),
                    color_palette=env_spec.get("color_palette"),
                    is_approved=False,
                    version=1,
                )
                self.db.add(new_env)
                self.db.flush()
                env_map[key] = new_env
                environments_synced += 1
            elif not existing_env.is_approved:
                if env_spec.get("description"):
                    existing_env.description = env_spec["description"]
                if env_spec.get("key_props") and not existing_env.key_props:
                    existing_env.key_props = env_spec["key_props"]
                environments_synced += 1

        # 3. Atualizar Memória Visual v1 (respeitando estética aprovada!)
        memory_data = result["memory_update"]
        if memory is None:
            memory = ProjectMemory(project_id=project.id, version=0)
            self.db.add(memory)

        if not memory.aesthetic_approved:
            memory.creative_direction = memory_data["creative_direction"]
            memory.cinematic_tone = memory_data.get("cinematic_tone")
            memory.color_palette = memory_data["color_palette"]
            memory.lighting_bible = memory_data["lighting_bible"]
            memory.camera_language = memory_data["camera_language"]
            memory.visual_references_summary = memory_data.get("visual_references_summary", [])
            memory.continuity_rules = memory_data["continuity_rules"]

        # Objetos recorrentes e snapshots das Bíblias permanecem isolados por project_id
        existing_objects_by_name = {
            str(o.get("name", "")).strip().lower(): o for o in (memory.recurring_objects or [])
        }
        for obj in analysis.get("important_objects", []):
            ok = str(obj.get("name", "")).strip().lower()
            if ok and ok not in existing_objects_by_name:
                existing_objects_by_name[ok] = obj
        memory.recurring_objects = list(existing_objects_by_name.values())

        memory.character_identities = [
            {
                "id": c.id,
                "name": c.name,
                "physical_description": c.physical_description,
                "wardrobe": c.wardrobe,
                "is_approved": c.is_approved,
            }
            for c in char_map.values()
        ]
        memory.environment_profiles = [
            {
                "id": e.id,
                "name": e.name,
                "location_type": e.location_type,
                "description": e.description,
                "time_of_day": e.time_of_day,
                "is_approved": e.is_approved,
            }
            for e in env_map.values()
        ]
        decisions = list(memory.previous_decisions or [])
        decisions.append(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "action": "pipeline_analyzed_script",
                "script_id": script.id,
                "note": (
                    "Direção estética aprovada preservada; Bíblias e objetos sincronizados."
                    if memory.aesthetic_approved
                    else f"Direção estética inicial definida via {result['model_used']}."
                ),
            }
        )
        memory.previous_decisions = decisions[-30:]
        memory.active_skills = result["skills_applied"]
        memory.version = (memory.version or 0) + 1

        # 4. Substituir cenas anteriores deste roteiro se solicitado
        if request.replace_existing_scenes:
            old_scenes = self.db.query(Scene).filter(Scene.script_id == script.id).all()
            for old in old_scenes:
                self.db.delete(old)
            self.db.flush()

        # 5. Persistir novas cenas completas do Storyboard MVP 0.2
        scenes_created = 0
        for scene_data in result["scenes"]:
            duration_val = int(
                scene_data.get("estimated_duration")
                or scene_data.get("duration_seconds")
                or 5
            )
            main_act = scene_data.get("main_action") or scene_data.get("action") or ""
            narr_ctx = scene_data.get("narrative_context") or ""

            scene = Scene(
                project_id=project.id,
                script_id=script.id,
                scene_number=scene_data["scene_number"],
                slugline=scene_data["slugline"],
                title=scene_data["title"],
                narrative_summary=narr_ctx or scene_data.get("visual_description") or main_act,
                narrative_context=narr_ctx,
                original_script_excerpt=scene_data.get("original_script_excerpt"),
                location=scene_data.get("location") or scene_data.get("environment_name") or "",
                time_of_day=scene_data.get("time_of_day") or "",
                emotional_tone=scene_data.get("emotional_tone") or "",
                shot_type=scene_data["shot_type"],
                framing=scene_data.get("framing") or "",
                lens=scene_data["lens"],
                camera_angle=scene_data["camera_angle"],
                depth_of_field=scene_data.get("depth_of_field") or "",
                camera_movement=scene_data["camera_movement"],
                composition=scene_data.get("composition") or "",
                character_blocking=scene_data.get("character_blocking", ""),
                main_action=main_act,
                secondary_actions=scene_data.get("secondary_actions"),
                lighting=scene_data.get("lighting", ""),
                color_temperature=scene_data.get("color_temperature") or "",
                color_palette=scene_data.get("color_palette") or "",
                atmosphere=scene_data.get("atmosphere", ""),
                visual_description=scene_data.get("visual_description") or narr_ctx,
                duration_seconds=duration_val,
                transition_in=scene_data.get("transition_in", "cut"),
                transition_out=scene_data.get("transition_out", "cut"),
                continuity_notes=scene_data.get("continuity_notes"),
                continuity_status=scene_data.get("continuity_status", "verified"),
                continuity_warnings=scene_data.get("continuity_warnings", []),
                confirmed_traits=scene_data.get("confirmed_traits", []),
                undefined_traits=scene_data.get("undefined_traits", []),
                applied_skills=scene_data.get("applied_skills", []),
                compiled_prompt=scene_data.get("compiled_prompt"),
                negative_prompt=scene_data.get("negative_prompt"),
                structured_prompt=scene_data.get("structured_prompt"),
                provider_payload_preview=scene_data.get("provider_payload_preview"),
                approval_status="pending_review",
                version=1,
            )

            for cname in scene_data.get("character_names") or []:
                matched_c = char_map.get(cname.strip().lower())
                if matched_c and matched_c not in scene.characters:
                    scene.characters.append(matched_c)

            env_name = (scene_data.get("environment_name") or "").strip().lower()
            matched_e = env_map.get(env_name)
            if not matched_e and env_name:
                for k, v in env_map.items():
                    if env_name in k or k in env_name:
                        matched_e = v
                        break
            if matched_e:
                scene.environments.append(matched_e)

            self.db.add(scene)
            scenes_created += 1

        script.status = "analyzed"
        script.model_used = result["model_used"]
        script.analysis_summary = {
            "logline": analysis.get("logline"),
            "narrative_structure": analysis.get("narrative_structure"),
            "conflicts_and_objectives": analysis.get("conflicts_and_objectives", []),
            "tone_and_mood": analysis.get("tone_and_mood"),
            "visual_themes": analysis.get("visual_themes", []),
            "important_objects": analysis.get("important_objects", []),
            "time_and_space_shifts": analysis.get("time_and_space_shifts", []),
            "explicit_facts": analysis.get("explicit_facts", []),
            "inferences": analysis.get("inferences", []),
            "beats_count": len(analysis.get("narrative_beats", [])),
            "scenes_planned": scenes_created,
        }
        if not project.logline and analysis.get("logline"):
            project.logline = analysis["logline"]
        project.status = "in_production"

        run.status = "completed"
        run.current_stage = "completed"
        run.current_agent = "Concluído"
        run.progress_percent = 100
        run.model_used = result["model_used"]
        run.total_tokens = result["total_tokens"]
        run.stages = result["stages"]

        record_revision(
            self.db,
            project_id=project.id,
            entity_type="script",
            entity_id=script.id,
            action="analyzed",
            summary=f"Roteiro '{script.title}' analisado ({scenes_created} cenas planejadas via {result['model_used']}).",
            version=script.version,
            actor="agent-pipeline",
            snapshot={
                "analysis_run_id": run.id,
                "scenes_created": scenes_created,
                "total_tokens": result["total_tokens"],
                "agents_executed": result["agents_executed"],
                "skills_applied": result["skills_applied"],
            },
        )
        self.db.commit()
        self.db.refresh(script)

        return ScriptAnalyzeResponse(
            script=ScriptRead.model_validate(script),
            analysis_run_id=run.id,
            model_used=result["model_used"],
            total_tokens=result["total_tokens"],
            scenes_created=scenes_created,
            characters_synced=characters_synced,
            environments_synced=environments_synced,
            important_objects=analysis.get("important_objects", []),
            creative_direction=memory.creative_direction,
            stages=[AnalysisStageRead(**s) for s in result["stages"]],
            agents_executed=result["agents_executed"],
            skills_applied=result["skills_applied"],
            warnings=result["warnings"],
        )

    async def reinterpret_scene(
        self, scene_id: str, request: SceneReinterpretRequest
    ) -> SceneRead:
        """Solicita nova interpretação cinematográfica para uma cena individual via IA."""
        scene_svc = SceneService(self.db)
        scene = scene_svc.get_scene(scene_id)
        project = self.db.query(Project).filter(Project.id == scene.project_id).first()
        if project is None:
            raise NotFoundError(f"Projeto '{scene.project_id}' não encontrado.")

        memory = (
            self.db.query(ProjectMemory)
            .filter(ProjectMemory.project_id == project.id)
            .first()
        )
        skills = self.skill_loader.load_all()
        context = AgentContext(
            project_id=project.id,
            project_title=project.title,
            visual_style=project.visual_style,
            aspect_ratio=project.aspect_ratio,
            skills=skills,
            model_override=request.model_override,
        )

        scene_payload = {
            "scene_number": scene.scene_number,
            "title": scene.title,
            "slugline": scene.slugline,
            "narrative_context": scene.narrative_context or scene.narrative_summary,
            "original_script_excerpt": scene.original_script_excerpt or "",
            "location": scene.location,
            "time_of_day": scene.time_of_day,
            "emotional_tone": scene.emotional_tone,
            "action": scene.main_action,
            "duration_seconds": scene.duration_seconds,
            "environment_name": scene.environments[0].name if scene.environments else scene.location,
            "character_names": [c.name for c in scene.characters],
            "continuity_notes": scene.continuity_notes or "",
        }

        cinematographer = CinematographerAgent(self.llm_provider, self.model_registry)
        updated_spec, _warnings, _meta = await cinematographer.reinterpret_single_scene(
            context,
            scene=scene_payload,
            creative_direction_obj=self._serialize_memory(memory),
            director_guidance=request.director_guidance,
        )

        # Auditoria visual após nova interpretação
        supervisor = VisualSupervisorAgent()
        sup_res = await supervisor.run(
            context,
            {
                "scenes": [updated_spec],
                "characters": [self._serialize_character(c) for c in scene.characters],
                "environments": [self._serialize_environment(e) for e in scene.environments],
                "approved_character_names": [c.name for c in scene.characters if c.is_approved],
                "approved_environment_names": [e.name for e in scene.environments if e.is_approved],
            },
        )
        audited = sup_res.data["scenes"][0]

        scene.shot_type = audited["shot_type"]
        scene.framing = audited["framing"]
        scene.camera_angle = audited["camera_angle"]
        scene.lens = audited["lens"]
        scene.depth_of_field = audited["depth_of_field"]
        scene.lighting = audited["lighting"]
        scene.color_temperature = audited["color_temperature"]
        scene.color_palette = audited["color_palette"]
        scene.camera_movement = audited["camera_movement"]
        scene.composition = audited["composition"]
        scene.atmosphere = audited["atmosphere"]
        scene.main_action = audited["main_action"]
        scene.visual_description = audited["visual_description"]
        scene.character_blocking = audited["character_blocking"]
        scene.secondary_actions = audited["secondary_actions"]
        scene.duration_seconds = audited["duration_seconds"]
        scene.continuity_status = audited["continuity_status"]
        scene.continuity_warnings = audited["continuity_warnings"]
        scene.confirmed_traits = audited["confirmed_traits"]
        scene.undefined_traits = audited["undefined_traits"]
        scene.approval_status = "pending_review"
        scene.version += 1
        if request.director_guidance:
            scene.director_notes = request.director_guidance

        # Recompilar prompt universal via Prompt Engineer
        scene_svc._compile_prompt_for_scene(scene)

        record_revision(
            self.db,
            project_id=scene.project_id,
            entity_type="scene",
            entity_id=scene.id,
            action="reinterpreted",
            summary=f"Cena {scene.scene_number} ('{scene.title}') reinterpretada por IA (v{scene.version}).",
            version=scene.version,
            actor="cinematographer-agent",
            snapshot={"guidance": request.director_guidance or ""},
        )
        self.db.commit()
        return SceneRead.model_validate(scene_svc.get_scene(scene.id))
