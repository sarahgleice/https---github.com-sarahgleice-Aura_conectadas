"""Agente 02: Creative Director — define proposta estética e linguagem visual via LLM."""

from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel, Field

from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.providers.llm_base import LLMProvider, ModelConfigRegistry


class CreativeDirectionOutput(BaseModel):
    narrative_intent: str
    aesthetic_proposal: str
    visual_language: str
    cinematic_tone: str
    descriptive_visual_references: list[str] = Field(default_factory=list)
    aesthetic_unity_rules: list[str] = Field(default_factory=list)
    color_palette: list[str] = Field(default_factory=list)
    lighting_bible: str
    camera_language: str


class CreativeDirectorAgent(BaseAgent):
    """Interpreta intenção narrativa e estabelece proposta estética e unidade visual via LLM."""

    order = 2
    slug = "creative_director"
    name = "Creative Director"
    role = (
        "Interpreta a intenção narrativa e define proposta estética, linguagem visual, "
        "tom cinematográfico e unidade estética do projeto."
    )
    skills_used = ("cinematic-realism", "visual-continuity")

    def __init__(self, llm_provider: LLMProvider, model_registry: ModelConfigRegistry) -> None:
        self.llm_provider = llm_provider
        self.model_registry = model_registry

    async def run(self, context: AgentContext, payload: dict[str, Any]) -> AgentResult:
        analysis: dict[str, Any] = payload.get("analysis", {})
        existing_memory: dict[str, Any] = payload.get("existing_memory") or {}
        aesthetic_approved = bool(existing_memory.get("aesthetic_approved", False))

        realism_skill = context.skills.get("cinematic-realism")
        realism_content = realism_skill.content if realism_skill else ""

        locked_note = ""
        if aesthetic_approved:
            locked_note = (
                "\nATENÇÃO — DIREÇÃO ESTÉTICA JÁ APROVADA PELO USUÁRIO:\n"
                f"Direção aprovada: {existing_memory.get('creative_direction', '')}\n"
                f"Tom aprovado: {existing_memory.get('cinematic_tone', '')}\n"
                f"Paleta aprovada: {existing_memory.get('color_palette', [])}\n"
                "NÃO altere ou contradiga estas decisões aprovadas; apenas consolide e respeite-as.\n"
            )

        system_prompt = (
            "Você é o Agente 02 (Creative Director) do estúdio cinematográfico IRA FLOW.\n"
            "Sua missão:\n"
            "1. Interpretar a intenção narrativa da obra sem modificar os fatos do roteiro.\n"
            "2. Estabelecer a proposta estética (`aesthetic_proposal`) e linguagem visual (`visual_language`).\n"
            "3. Definir o tom cinematográfico (`cinematic_tone`) e referências visuais descritivas (`descriptive_visual_references`).\n"
            "4. Estabelecer regras de unidade estética (`aesthetic_unity_rules`), paleta (`color_palette`), "
            "bíblia de iluminação (`lighting_bible`) e linguagem de câmera (`camera_language`).\n"
            "REGRA: Nunca modifique a narrativa original do roteiro.\n"
            f"{locked_note}\n"
            f"=== SKILL OBRIGATÓRIA: cinematic-realism ===\n{realism_content}"
        )

        user_prompt = (
            f"Projeto: {context.project_title}\n"
            f"Aspect Ratio: {context.aspect_ratio}\n"
            f"Estilo base escolhido pelo usuário: {context.visual_style}\n\n"
            "Síntese da análise do roteiro (Script Analyst):\n"
            f"{json.dumps(analysis, ensure_ascii=False)}"
        )

        model_cfg = self.model_registry.get_for_role(self.slug, context.model_override)
        output, llm_meta = await self.llm_provider.generate_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_schema=CreativeDirectionOutput,
            model_config=model_cfg,
        )

        data = output.model_dump()
        # Se a estética já estava aprovada pelo usuário, preserva os valores aprovados
        if aesthetic_approved:
            creative_direction = existing_memory.get("creative_direction") or data["aesthetic_proposal"]
            cinematic_tone = existing_memory.get("cinematic_tone") or data["cinematic_tone"]
            color_palette = existing_memory.get("color_palette") or data["color_palette"]
            lighting_bible = existing_memory.get("lighting_bible") or data["lighting_bible"]
            camera_language = existing_memory.get("camera_language") or data["camera_language"]
        else:
            creative_direction = (
                f"{data['aesthetic_proposal']} | Linguagem visual: {data['visual_language']}"
            )
            cinematic_tone = data["cinematic_tone"]
            color_palette = data["color_palette"][:6]
            lighting_bible = data["lighting_bible"]
            camera_language = data["camera_language"]

        return AgentResult(
            agent_slug=self.slug,
            status="completed",
            data={
                **data,
                "creative_direction": creative_direction,
                "cinematic_tone": cinematic_tone,
                "color_palette": color_palette,
                "lighting_bible": lighting_bible,
                "camera_language": camera_language,
                "visual_references_summary": data["descriptive_visual_references"],
                "continuity_rules": [
                    "Tratar Character Bible, Environment Bible e referências aprovadas como fonte de verdade visual.",
                    *data["aesthetic_unity_rules"],
                ],
            },
            metadata=llm_meta,
        )
