"""Agente 05: Cinematographer — define parâmetros completos de fotografia via LLM e valida óptica."""

from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel, Field

from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.providers.llm_base import LLMProvider, ModelConfigRegistry

VALID_SHOT_TYPES = {"EWS", "WS", "MWS", "MS", "MCU", "CU", "ECU", "OTS", "POV", "INSERT"}


class CinematographySceneSpec(BaseModel):
    scene_number: int = Field(..., ge=1)
    shot_type: str
    framing: str
    camera_angle: str
    lens: str
    depth_of_field: str
    lighting: str
    color_temperature: str
    color_palette: str
    camera_movement: str
    composition: str
    atmosphere: str
    visual_action: str
    visual_description: str
    character_blocking: str = ""
    secondary_actions: str = ""
    estimated_duration: int = Field(default=5, ge=2, le=15)


class CinematographyPlanOutput(BaseModel):
    scenes: list[CinematographySceneSpec] = Field(..., min_length=1)


class CinematographerAgent(BaseAgent):
    """Define direção de fotografia completa de cada cena respeitando Skills e narrativa."""

    order = 5
    slug = "cinematographer"
    name = "Cinematographer"
    role = (
        "Define tipo de plano, enquadramento, ângulo, lente, profundidade de campo, "
        "iluminação, temperatura de cor, movimento, composição, atmosfera e ação visual."
    )
    skills_used = ("cinematic-realism", "cinematic-direction")

    def __init__(self, llm_provider: LLMProvider, model_registry: ModelConfigRegistry) -> None:
        self.llm_provider = llm_provider
        self.model_registry = model_registry

    def _apply_optical_guardrails(
        self,
        base_scene: dict[str, Any],
        cinema_spec: dict[str, Any],
        context: AgentContext,
    ) -> tuple[dict[str, Any], list[str]]:
        warnings: list[str] = []
        updated = dict(base_scene)
        idx = int(updated.get("scene_number") or cinema_spec.get("scene_number") or 1)

        shot = str(cinema_spec.get("shot_type", "MS")).upper().strip()
        if shot not in VALID_SHOT_TYPES:
            warnings.append(
                f"Cena {idx}: shot_type '{shot}' normalizado para 'MS' conforme Skill cinematic-direction."
            )
            shot = "MS"

        duration = int(
            cinema_spec.get("estimated_duration") or updated.get("duration_seconds") or 5
        )
        if duration < 2 or duration > 15:
            warnings.append(
                f"Cena {idx}: duração {duration}s ajustada para faixa válida (4-8s)."
            )
            duration = max(4, min(duration, 8))

        updated.update(
            {
                "shot_type": shot,
                "framing": cinema_spec.get("framing") or f"Enquadramento {shot}",
                "camera_angle": cinema_spec.get("camera_angle") or "eye-level",
                "lens": cinema_spec.get("lens")
                or ("35mm cinema prime" if shot in {"WS", "MWS", "EWS"} else "50mm cinema prime"),
                "depth_of_field": cinema_spec.get("depth_of_field")
                or "f/2.8 com foco seletivo no sujeito principal",
                "lighting": cinema_spec.get("lighting")
                or "Iluminação naturalista motivada com contraste suave",
                "color_temperature": cinema_spec.get("color_temperature") or "4800K equilibrado",
                "color_palette": cinema_spec.get("color_palette") or "Tons naturais contidos",
                "camera_movement": cinema_spec.get("camera_movement") or "static",
                "composition": cinema_spec.get("composition")
                or "Regra dos terços com lookroom natural",
                "atmosphere": cinema_spec.get("atmosphere") or "Atmosfera natural realista",
                "main_action": cinema_spec.get("visual_action") or updated.get("action") or "",
                "visual_description": cinema_spec.get("visual_description")
                or updated.get("narrative_context")
                or "",
                "character_blocking": cinema_spec.get("character_blocking") or "",
                "secondary_actions": cinema_spec.get("secondary_actions") or "",
                "duration_seconds": duration,
                "estimated_duration": duration,
            }
        )

        applied = list(updated.get("applied_skills") or [])
        for skill_slug in ("cinematic-realism", "cinematic-direction"):
            if skill_slug in context.skills and skill_slug not in applied:
                applied.append(skill_slug)
        updated["applied_skills"] = applied
        return updated, warnings

    async def run(self, context: AgentContext, payload: dict[str, Any]) -> AgentResult:
        scenes: list[dict[str, Any]] = payload.get("scenes", [])
        creative_direction_obj: dict[str, Any] = payload.get("creative_direction_obj", {})

        realism_skill = context.skills.get("cinematic-realism")
        direction_skill = context.skills.get("cinematic-direction")
        realism_content = realism_skill.content if realism_skill else ""
        direction_content = direction_skill.content if direction_skill else ""

        system_prompt = (
            "Você é o Agente 05 (Cinematographer) do estúdio cinematográfico IRA FLOW.\n"
            "Para cada cena planejada, defina a direção fotográfica completa respeitando o contexto narrativo, "
            "a direção criativa e as diretrizes das Skills:\n"
            "- `shot_type`: escolha exatamente entre EWS, WS, MWS, MS, MCU, CU, ECU, OTS, POV, INSERT.\n"
            "- `framing`: descrição precisa do recorte de quadro (headroom, lookroom, primeiro plano/fundo).\n"
            "- `camera_angle`, `lens`, `depth_of_field`.\n"
            "- `lighting`, `color_temperature` (ex.: '3200K tungstênio quente' ou '5600K luz natural'), `color_palette`.\n"
            "- `camera_movement` com física realista, `composition`, `atmosphere`, `visual_action`, `visual_description`, "
            "`character_blocking`, `secondary_actions` e `estimated_duration` (2..15s).\n\n"
            f"=== SKILL OBRIGATÓRIA: cinematic-realism ===\n{realism_content}\n\n"
            f"=== SKILL OBRIGATÓRIA: cinematic-direction ===\n{direction_content}"
        )

        user_prompt = (
            f"Projeto: {context.project_title} ({context.aspect_ratio})\n"
            f"Direção Criativa:\n{json.dumps(creative_direction_obj, ensure_ascii=False)}\n\n"
            f"Cenas para decupagem fotográfica ({len(scenes)} cenas — retorne exatamente o mesmo número de cenas):\n"
            f"{json.dumps(scenes, ensure_ascii=False)}"
        )

        model_cfg = self.model_registry.get_for_role(self.slug, context.model_override)
        output, llm_meta = await self.llm_provider.generate_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_schema=CinematographyPlanOutput,
            model_config=model_cfg,
        )

        specs_by_num = {s.scene_number: s.model_dump() for s in output.scenes}
        all_warnings: list[str] = []
        refined_scenes: list[dict[str, Any]] = []

        for idx, base_scene in enumerate(scenes, start=1):
            num = int(base_scene.get("scene_number") or idx)
            spec = specs_by_num.get(num) or (
                output.scenes[idx - 1].model_dump() if idx - 1 < len(output.scenes) else {}
            )
            merged, scene_warnings = self._apply_optical_guardrails(base_scene, spec, context)
            all_warnings.extend(scene_warnings)
            refined_scenes.append(merged)

        return AgentResult(
            agent_slug=self.slug,
            status="completed",
            data={"scenes": refined_scenes},
            warnings=all_warnings,
            metadata=llm_meta,
        )

    async def reinterpret_single_scene(
        self,
        context: AgentContext,
        *,
        scene: dict[str, Any],
        creative_direction_obj: dict[str, Any],
        director_guidance: str | None = None,
    ) -> tuple[dict[str, Any], list[str], dict[str, Any]]:
        """Reinterpreta uma única cena sob nova orientação criativa ou correção."""
        guidance_text = director_guidance.strip() if director_guidance else "Aprimorar enquadramento, realismo e clareza visual."
        payload = {
            "scenes": [scene],
            "creative_direction_obj": {
                **creative_direction_obj,
                "director_reinterpretation_guidance": guidance_text,
            },
        }
        res = await self.run(context, payload)
        return res.data["scenes"][0], res.warnings, res.metadata
