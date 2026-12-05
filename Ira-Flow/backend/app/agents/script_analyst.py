"""Agente 01: Script Analyst — interpreta integralmente o roteiro sem inventar eventos."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.providers.llm_base import LLMProvider, ModelConfigRegistry


class ExtractedCharacterSpec(BaseModel):
    name: str
    role: str = "Personagem"
    is_protagonist: bool = False
    apparent_age: str = "Adulto"
    physical_description: str
    hair_description: str = ""
    wardrobe: str = ""
    accessories: str = ""
    personality_notes: str = ""
    explicit_facts: list[str] = Field(default_factory=list)
    inferences: list[str] = Field(default_factory=list)


class ExtractedEnvironmentSpec(BaseModel):
    name: str
    location_type: str = "INT"
    description: str
    architecture_style: str = ""
    key_props: str = ""
    lighting_notes: str = ""
    time_of_day: str = "Dia"
    weather_atmosphere: str = "Natural"
    color_palette: str = ""
    explicit_facts: list[str] = Field(default_factory=list)
    inferences: list[str] = Field(default_factory=list)


class ImportantObjectSpec(BaseModel):
    name: str
    description: str
    narrative_significance: str = ""
    location_or_owner: str = ""


class NarrativeBeat(BaseModel):
    beat_number: int = Field(..., ge=1)
    title: str
    location_name: str
    time_of_day: str = ""
    characters_involved: list[str] = Field(default_factory=list)
    dramatic_purpose: str
    summary: str
    original_script_excerpt: str = ""


class ScriptAnalysisOutput(BaseModel):
    logline: str
    narrative_structure: str = ""
    conflicts_and_objectives: list[str] = Field(default_factory=list)
    tone_and_mood: str
    visual_themes: list[str] = Field(default_factory=list)
    suggested_color_palette: list[str] = Field(default_factory=list)
    characters: list[ExtractedCharacterSpec] = Field(default_factory=list)
    environments: list[ExtractedEnvironmentSpec] = Field(default_factory=list)
    important_objects: list[ImportantObjectSpec] = Field(default_factory=list)
    events_and_actions: list[str] = Field(default_factory=list)
    time_and_space_shifts: list[str] = Field(default_factory=list)
    explicit_facts: list[str] = Field(default_factory=list)
    inferences: list[str] = Field(default_factory=list)
    narrative_beats: list[NarrativeBeat] = Field(..., min_length=1)


class ScriptAnalystAgent(BaseAgent):
    """Analisa o roteiro bruto via LLM real sem inventar acontecimentos ausentes do texto."""

    order = 1
    slug = "script_analyst"
    name = "Script Analyst"
    role = (
        "Interpreta o roteiro, estrutura narrativa, personagens, ambientes, objetos, "
        "mudanças temporais/espaciais e separa fatos explícitos de inferências."
    )
    skills_used = ("visual-continuity",)

    def __init__(self, llm_provider: LLMProvider, model_registry: ModelConfigRegistry) -> None:
        self.llm_provider = llm_provider
        self.model_registry = model_registry

    async def run(self, context: AgentContext, payload: dict[str, Any]) -> AgentResult:
        raw_script: str = payload["raw_script"]
        language: str = payload.get("language", "pt-BR")
        existing_characters: list[str] = payload.get("existing_character_names", [])
        existing_environments: list[str] = payload.get("existing_environment_names", [])

        continuity_skill = context.skills.get("visual-continuity")
        skill_content = continuity_skill.content if continuity_skill else ""

        system_prompt = (
            "Você é o Agente 01 (Script Analyst) do estúdio cinematográfico IRA FLOW.\n"
            "Leia integralmente o roteiro e execute com rigor técnico:\n"
            "1. Identificar estrutura narrativa (`narrative_structure`), conflitos e objetivos (`conflicts_and_objectives`).\n"
            "2. Identificar protagonistas (`is_protagonist: true`) e personagens secundários, extraindo "
            "características físicas, vestuário e acessórios para a Character Bible.\n"
            "3. Identificar ambientes e locações para a Environment Bible.\n"
            "4. Identificar objetos importantes (`important_objects`) com relevância narrativa ou visual.\n"
            "5. Extrair acontecimentos e ações (`events_and_actions`) e mudanças temporais/espaciais (`time_and_space_shifts`).\n"
            "6. Separar explicitamente fatos textuais (`explicit_facts`) de inferências visuais (`inferences`).\n"
            "7. Dividir em `narrative_beats` preservando trechos reais do roteiro em `original_script_excerpt`.\n"
            "REGRA CRÍTICA: NÃO invente acontecimentos, personagens ou reviravoltas que não estejam no roteiro.\n"
            "Mantenha consistência com nomes já cadastrados no projeto quando aplicável.\n\n"
            f"=== SKILL OBRIGATÓRIA: visual-continuity ===\n{skill_content}"
        )

        user_prompt = (
            f"Projeto: {context.project_title}\n"
            f"Estilo visual alvo: {context.visual_style}\n"
            f"Idioma de saída: {language}\n"
            f"Personagens já cadastrados na Bíblia: {existing_characters or 'Nenhum'}\n"
            f"Ambientes já cadastrados na Bíblia: {existing_environments or 'Nenhum'}\n\n"
            "ROTEIRO INTEGRAL:\n"
            f"{raw_script}"
        )

        model_cfg = self.model_registry.get_for_role(self.slug, context.model_override)
        output, llm_meta = await self.llm_provider.generate_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_schema=ScriptAnalysisOutput,
            model_config=model_cfg,
        )

        return AgentResult(
            agent_slug=self.slug,
            status="completed",
            data={"analysis": output.model_dump()},
            metadata=llm_meta,
        )
