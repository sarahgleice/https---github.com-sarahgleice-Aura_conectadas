"""Orquestrador coordenado dos 6 agentes de inteligência cinematográfica do IRA FLOW."""

from __future__ import annotations

import time
from typing import Any

from app.agents.base import AgentContext, SkillLoader, StageUpdateCallback
from app.agents.cinematographer import CinematographerAgent
from app.agents.creative_director import CreativeDirectorAgent
from app.agents.production_manager import ProductionManagerAgent
from app.agents.prompt_engineer import PromptEngineerAgent
from app.agents.scene_architect import SceneArchitectAgent
from app.agents.script_analyst import ScriptAnalystAgent
from app.agents.visual_supervisor import VisualSupervisorAgent
from app.providers.llm_base import LLMProvider, ModelConfigRegistry


def get_agent_catalog() -> list[dict[str, Any]]:
    """Retorna metadados dos 7 agentes da arquitetura do IRA FLOW."""
    return [
        {
            "order": 1,
            "slug": "script_analyst",
            "name": "Script Analyst",
            "role": "Interpreta roteiro, conflitos, objetos, mudanças temporais/espaciais e fatos vs inferências.",
            "status": "active",
            "description": "Inferência estruturada via OpenRouter LLM aplicando Skill visual-continuity.",
            "skills_used": ["visual-continuity"],
        },
        {
            "order": 2,
            "slug": "creative_director",
            "name": "Creative Director",
            "role": "Define proposta estética, linguagem visual, tom cinematográfico e unidade estética.",
            "status": "active",
            "description": "Inferência via OpenRouter LLM aplicando Skill cinematic-realism sem alterar a narrativa.",
            "skills_used": ["cinematic-realism", "visual-continuity"],
        },
        {
            "order": 3,
            "slug": "scene_architect",
            "name": "Scene Architect",
            "role": "Divide o roteiro em cenas com início/fim, ações sequenciais, locais e duração estimada.",
            "status": "active",
            "description": "Inferência via OpenRouter LLM aplicando Skills cinematic-direction e visual-continuity.",
            "skills_used": ["cinematic-direction", "visual-continuity"],
        },
        {
            "order": 4,
            "slug": "visual_supervisor",
            "name": "Visual Supervisor",
            "role": "Audita Character/Environment Bible, preserva traços aprovados e separa traços indefinidos.",
            "status": "active",
            "description": "Verificação determinística contra Bíblias aprovadas e Memória Visual do projeto.",
            "skills_used": ["visual-continuity"],
        },
        {
            "order": 5,
            "slug": "cinematographer",
            "name": "Cinematographer",
            "role": "Define plano, enquadramento, ângulo, lente, DoF, iluminação, cor, movimento e composição.",
            "status": "active",
            "description": "Inferência via OpenRouter LLM + guardrails ópticos aplicando Skills cinematic-realism e cinematic-direction.",
            "skills_used": ["cinematic-realism", "cinematic-direction"],
        },
        {
            "order": 6,
            "slug": "prompt_engineer",
            "name": "Prompt Engineer",
            "role": "Compila especificações aprovadas em formato universal estruturado e adaptador de provedor.",
            "status": "active",
            "description": "Gera prompt universal de 10 blocos agnóstico a provedor e preview de payload.",
            "skills_used": ["cinematic-realism", "visual-continuity", "cinematic-direction"],
        },
        {
            "order": 7,
            "slug": "production_manager",
            "name": "Production Manager",
            "role": "Controla solicitações, filas, status, erros e arquivos gerados.",
            "status": "baseline",
            "description": "Prepara e enfileira GenerationJobs validados; disparo assíncrono real aguarda ativação do provedor de vídeo.",
            "skills_used": ["cinematic-realism", "visual-continuity", "cinematic-direction"],
        },
    ]


class ProductionPipelineOrchestrator:
    """Coordena os 6 agentes de análise e direção com rastreamento de progresso por etapa."""

    PIPELINE_STAGES = [
        ("script_analyst", "Script Analyst", "Interpretação do Roteiro", 15),
        ("creative_director", "Creative Director", "Direção Criativa", 32),
        ("scene_architect", "Scene Architect", "Arquitetura de Cenas", 52),
        ("visual_supervisor", "Visual Supervisor", "Supervisão Visual", 68),
        ("cinematographer", "Cinematographer", "Direção de Fotografia", 86),
        ("prompt_engineer", "Prompt Engineer", "Engenharia de Prompts", 100),
    ]

    def __init__(
        self,
        *,
        llm_provider: LLMProvider,
        model_registry: ModelConfigRegistry,
        skill_loader: SkillLoader,
    ) -> None:
        self.skill_loader = skill_loader
        self.script_analyst = ScriptAnalystAgent(llm_provider, model_registry)
        self.creative_director = CreativeDirectorAgent(llm_provider, model_registry)
        self.scene_architect = SceneArchitectAgent(llm_provider, model_registry)
        self.visual_supervisor = VisualSupervisorAgent()
        self.cinematographer = CinematographerAgent(llm_provider, model_registry)
        self.prompt_engineer = PromptEngineerAgent()
        self.production_manager = ProductionManagerAgent()

    @staticmethod
    def initial_stage_records() -> list[dict[str, Any]]:
        return [
            {
                "stage": slug,
                "agent": agent_name,
                "label": label,
                "status": "pending",
                "model": None,
                "tokens": 0,
                "latency_ms": None,
                "summary": None,
            }
            for slug, agent_name, label, _pct in ProductionPipelineOrchestrator.PIPELINE_STAGES
        ]

    async def _emit(
        self,
        callback: StageUpdateCallback | None,
        stages: list[dict[str, Any]],
        *,
        current_stage: str,
        current_agent: str,
        progress_percent: int,
        total_tokens: int,
        model_used: str | None = None,
    ) -> None:
        if callback is None:
            return
        await callback(
            {
                "current_stage": current_stage,
                "current_agent": current_agent,
                "progress_percent": progress_percent,
                "stages": [dict(s) for s in stages],
                "total_tokens": total_tokens,
                "model_used": model_used,
            }
        )

    async def analyze_and_plan(
        self,
        *,
        project_id: str,
        project_title: str,
        visual_style: str,
        aspect_ratio: str,
        raw_script: str,
        language: str,
        existing_characters: list[dict[str, Any]],
        existing_environments: list[dict[str, Any]],
        existing_memory: dict[str, Any] | None = None,
        model_override: str | None = None,
        on_stage_update: StageUpdateCallback | None = None,
    ) -> dict[str, Any]:
        skills = self.skill_loader.load_all()
        context = AgentContext(
            project_id=project_id,
            project_title=project_title,
            visual_style=visual_style,
            aspect_ratio=aspect_ratio,
            skills=skills,
            model_override=model_override,
            on_stage_update=on_stage_update,
        )

        stages = self.initial_stage_records()
        agents_executed: list[str] = []
        warnings: list[str] = []
        total_tokens = 0
        models_used: list[str] = []

        def _record_meta(idx: int, meta: dict[str, Any], summary: str) -> None:
            nonlocal total_tokens
            usage = meta.get("usage") if isinstance(meta.get("usage"), dict) else {}
            tokens = int(usage.get("total_tokens") or 0)
            total_tokens += tokens
            model = meta.get("model")
            if model and model not in models_used:
                models_used.append(str(model))
            stages[idx]["status"] = "completed"
            stages[idx]["model"] = model
            stages[idx]["tokens"] = tokens
            stages[idx]["latency_ms"] = meta.get("latency_ms")
            stages[idx]["summary"] = summary

        # --- Etapa 1: Script Analyst ---
        stages[0]["status"] = "running"
        await self._emit(
            on_stage_update,
            stages,
            current_stage="script_analyst",
            current_agent=self.script_analyst.name,
            progress_percent=5,
            total_tokens=total_tokens,
        )
        analyst_res = await self.script_analyst.run(
            context,
            {
                "raw_script": raw_script,
                "language": language,
                "existing_character_names": [c["name"] for c in existing_characters],
                "existing_environment_names": [e["name"] for e in existing_environments],
            },
        )
        agents_executed.append(self.script_analyst.name)
        analysis = analyst_res.data["analysis"]
        _record_meta(
            0,
            analyst_res.metadata,
            f"{len(analysis.get('characters', []))} personagens, {len(analysis.get('environments', []))} ambientes, {len(analysis.get('narrative_beats', []))} beats.",
        )

        # --- Etapa 2: Creative Director ---
        stages[1]["status"] = "running"
        await self._emit(
            on_stage_update,
            stages,
            current_stage="creative_director",
            current_agent=self.creative_director.name,
            progress_percent=22,
            total_tokens=total_tokens,
            model_used=models_used[-1] if models_used else None,
        )
        director_res = await self.creative_director.run(
            context,
            {"analysis": analysis, "existing_memory": existing_memory or {}},
        )
        agents_executed.append(self.creative_director.name)
        _record_meta(
            1,
            director_res.metadata,
            f"Tom: {director_res.data.get('cinematic_tone', '')[:80]}",
        )

        # --- Etapa 3: Scene Architect ---
        stages[2]["status"] = "running"
        await self._emit(
            on_stage_update,
            stages,
            current_stage="scene_architect",
            current_agent=self.scene_architect.name,
            progress_percent=40,
            total_tokens=total_tokens,
            model_used=models_used[-1] if models_used else None,
        )
        architect_res = await self.scene_architect.run(
            context,
            {
                "raw_script": raw_script,
                "analysis": analysis,
                "creative_direction_obj": director_res.data,
                "language": language,
            },
        )
        agents_executed.append(self.scene_architect.name)
        scenes = architect_res.data["scenes"]
        _record_meta(
            2,
            architect_res.metadata,
            f"{len(scenes)} cenas arquitetadas em sequência.",
        )

        # --- Etapa 4: Visual Supervisor (mescla Bíblias aprovadas do DB + extraídas) ---
        stages[3]["status"] = "running"
        await self._emit(
            on_stage_update,
            stages,
            current_stage="visual_supervisor",
            current_agent=self.visual_supervisor.name,
            progress_percent=60,
            total_tokens=total_tokens,
            model_used=models_used[-1] if models_used else None,
        )
        t_sup = time.perf_counter()
        merged_chars = self._merge_bible_records(existing_characters, analysis.get("characters", []))
        merged_envs = self._merge_bible_records(existing_environments, analysis.get("environments", []))
        supervisor_res = await self.visual_supervisor.run(
            context,
            {
                "scenes": scenes,
                "characters": merged_chars,
                "environments": merged_envs,
                "approved_character_names": [
                    c["name"] for c in existing_characters if c.get("is_approved")
                ],
                "approved_environment_names": [
                    e["name"] for e in existing_environments if e.get("is_approved")
                ],
            },
        )
        agents_executed.append(self.visual_supervisor.name)
        warnings.extend(supervisor_res.warnings)
        scenes = supervisor_res.data["scenes"]
        stages[3]["status"] = "completed"
        stages[3]["latency_ms"] = round((time.perf_counter() - t_sup) * 1000, 1)
        stages[3]["summary"] = (
            f"Auditoria concluída ({len(supervisor_res.warnings)} alerta(s) de continuidade)."
        )

        # --- Etapa 5: Cinematographer ---
        stages[4]["status"] = "running"
        await self._emit(
            on_stage_update,
            stages,
            current_stage="cinematographer",
            current_agent=self.cinematographer.name,
            progress_percent=74,
            total_tokens=total_tokens,
            model_used=models_used[-1] if models_used else None,
        )
        cinema_res = await self.cinematographer.run(
            context,
            {"scenes": scenes, "creative_direction_obj": director_res.data},
        )
        agents_executed.append(self.cinematographer.name)
        warnings.extend(cinema_res.warnings)
        scenes = cinema_res.data["scenes"]
        _record_meta(
            4,
            cinema_res.metadata,
            f"Parâmetros fotográficos definidos para {len(scenes)} cenas.",
        )

        # --- Etapa 6: Prompt Engineer ---
        stages[5]["status"] = "running"
        await self._emit(
            on_stage_update,
            stages,
            current_stage="prompt_engineer",
            current_agent=self.prompt_engineer.name,
            progress_percent=90,
            total_tokens=total_tokens,
            model_used=models_used[-1] if models_used else None,
        )
        t_pe = time.perf_counter()
        prompt_res = await self.prompt_engineer.run(
            context,
            {
                "scenes": scenes,
                "characters": merged_chars,
                "environments": merged_envs,
            },
        )
        agents_executed.append(self.prompt_engineer.name)
        scenes = prompt_res.data["scenes"]
        stages[5]["status"] = "completed"
        stages[5]["latency_ms"] = round((time.perf_counter() - t_pe) * 1000, 1)
        stages[5]["summary"] = f"{len(scenes)} prompts estruturados universais compilados."

        primary_model = models_used[0] if models_used else (model_override or "openrouter")
        await self._emit(
            on_stage_update,
            stages,
            current_stage="completed",
            current_agent="Concluído",
            progress_percent=100,
            total_tokens=total_tokens,
            model_used=primary_model,
        )

        return {
            "analysis": analysis,
            "memory_update": director_res.data,
            "scenes": scenes,
            "model_used": primary_model,
            "total_tokens": total_tokens,
            "stages": stages,
            "agents_executed": agents_executed,
            "skills_applied": list(skills.keys()),
            "warnings": warnings,
        }

    @staticmethod
    def _merge_bible_records(
        existing: list[dict[str, Any]], extracted: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """Preserva registros aprovados do banco como fonte de verdade e complementa rascunhos."""
        merged: dict[str, dict[str, Any]] = {}
        for item in existing:
            key = item["name"].strip().lower()
            merged[key] = dict(item)
        for item in extracted:
            key = item["name"].strip().lower()
            if key not in merged:
                merged[key] = {**item, "is_approved": False}
            elif not merged[key].get("is_approved"):
                # Preenche apenas campos vazios em rascunhos não aprovados
                for k, v in item.items():
                    if v and not merged[key].get(k):
                        merged[key][k] = v
        return list(merged.values())
