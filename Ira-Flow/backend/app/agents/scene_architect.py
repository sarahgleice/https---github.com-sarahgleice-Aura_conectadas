"""Agente 03: Scene Architect — divide o roteiro em cenas estruturadas com continuidade."""

from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel, Field

from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.providers.llm_base import LLMProvider, ModelConfigRegistry


class ArchitectedSceneSpec(BaseModel):
    scene_number: int = Field(..., ge=1)
    title: str
    slugline: str
    narrative_context: str
    original_script_excerpt: str = ""
    scene_start_cue: str = ""
    scene_end_cue: str = ""
    location: str
    time_of_day: str = "Dia"
    environment_name: str
    character_names: list[str] = Field(default_factory=list)
    important_objects: list[str] = Field(default_factory=list)
    ordered_actions: list[str] = Field(default_factory=list)
    action: str
    emotional_tone: str = "Contido"
    estimated_duration: int = Field(default=5, ge=2, le=15)
    transition_in: str = "cut"
    transition_out: str = "cut"
    continuity_notes: str = ""


class SceneArchitectureOutput(BaseModel):
    scenes: list[ArchitectedSceneSpec] = Field(..., min_length=1)


class SceneArchitectAgent(BaseAgent):
    """Transforma roteiro, beats e direção criativa em cenas sequenciais com início/fim e duração."""

    order = 3
    slug = "scene_architect"
    name = "Scene Architect"
    role = (
        "Divide o roteiro em cenas, define início/fim, sequência de ações, personagens, "
        "ambientes, continuidade narrativa e duração estimada."
    )
    skills_used = ("cinematic-direction", "visual-continuity")

    def __init__(self, llm_provider: LLMProvider, model_registry: ModelConfigRegistry) -> None:
        self.llm_provider = llm_provider
        self.model_registry = model_registry

    async def run(self, context: AgentContext, payload: dict[str, Any]) -> AgentResult:
        raw_script: str = payload["raw_script"]
        analysis: dict[str, Any] = payload["analysis"]
        creative_direction_obj: dict[str, Any] = payload.get("creative_direction_obj", {})
        language: str = payload.get("language", "pt-BR")

        direction_skill = context.skills.get("cinematic-direction")
        continuity_skill = context.skills.get("visual-continuity")
        direction_content = direction_skill.content if direction_skill else ""
        continuity_content = continuity_skill.content if continuity_skill else ""

        system_prompt = (
            "Você é o Agente 03 (Scene Architect) do estúdio cinematográfico IRA FLOW.\n"
            "Divida o roteiro em uma sequência ordenada de cenas atômicas prontas para direção fotográfica:\n"
            "- Defina `scene_number`, `title`, `slugline`, `narrative_context` e `original_script_excerpt` fiel ao texto.\n"
            "- Defina ponto de início (`scene_start_cue`) e ponto de corte/fim (`scene_end_cue`).\n"
            "- Liste `ordered_actions` em ordem cronológica e sintetize a ação dramática em `action`.\n"
            "- Use exatamente os nomes canônicos de `characters` e `environments` presentes na análise.\n"
            "- Informe `location`, `time_of_day`, `important_objects`, `emotional_tone`, "
            "`estimated_duration` (entre 4 e 8 segundos quando possível; limites 2..15s), "
            "`transition_in`, `transition_out` e `continuity_notes`.\n"
            "REGRA: Não invente eventos fora do roteiro.\n\n"
            f"=== SKILL OBRIGATÓRIA: cinematic-direction ===\n{direction_content}\n\n"
            f"=== SKILL OBRIGATÓRIA: visual-continuity ===\n{continuity_content}"
        )

        user_prompt = (
            f"Projeto: {context.project_title} ({context.aspect_ratio})\n"
            f"Idioma: {language}\n\n"
            f"Direção Criativa (Creative Director):\n"
            f"{json.dumps(creative_direction_obj, ensure_ascii=False)}\n\n"
            f"Análise Estruturada (Script Analyst):\n"
            f"{json.dumps(analysis, ensure_ascii=False)}\n\n"
            f"Roteiro original integral:\n{raw_script}"
        )

        model_cfg = self.model_registry.get_for_role(self.slug, context.model_override)
        output, llm_meta = await self.llm_provider.generate_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_schema=SceneArchitectureOutput,
            model_config=model_cfg,
        )

        return AgentResult(
            agent_slug=self.slug,
            status="completed",
            data={"scenes": [scene.model_dump() for scene in output.scenes]},
            metadata=llm_meta,
        )
