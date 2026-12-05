"""Base de agentes, carregador dinâmico de Skills e callback de progresso."""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class SkillDefinition:
    """Representação carregada de uma Skill Markdown com frontmatter YAML."""

    slug: str
    name: str
    version: str
    description: str
    file_path: str
    content: str


class SkillLoader:
    """Carrega e indexa as Skills de `.agents/skills/` como regras reutilizáveis."""

    def __init__(self, skills_dir: Path) -> None:
        self.skills_dir = skills_dir

    def load_all(self) -> dict[str, SkillDefinition]:
        skills: dict[str, SkillDefinition] = {}
        if not self.skills_dir.exists():
            return skills

        for skill_file in sorted(self.skills_dir.glob("*/SKILL.md")):
            slug = skill_file.parent.name
            raw = skill_file.read_text(encoding="utf-8")
            meta, body = self._parse_frontmatter(raw)
            skills[slug] = SkillDefinition(
                slug=slug,
                name=meta.get("name", slug),
                version=meta.get("version", "1.0.0"),
                description=meta.get("description", ""),
                file_path=str(skill_file),
                content=body.strip(),
            )
        return skills

    @staticmethod
    def extract_negative_constraints(skills: dict[str, SkillDefinition]) -> str:
        """Extrai guardrails negativos diretamente de `cinematic-realism/SKILL.md` sem duplicar."""
        realism = skills.get("cinematic-realism")
        if realism:
            # Captura bloco backtick na seção de Guardrails negativos
            match = re.search(
                r"Guardrails negativos obrigatórios[\s\S]*?`([^`]+)`",
                realism.content,
                re.IGNORECASE,
            )
            if match:
                return match.group(1).strip()
        return (
            "plastic skin, wax figure, airbrushed face, CGI render, 3D octane aesthetic, "
            "oversaturated neon, HDR glow, uncanny valley, deformed hands, extra fingers, "
            "rubbery motion, morphing geometry, artificial lens flare, stock video look"
        )

    @staticmethod
    def _parse_frontmatter(raw: str) -> tuple[dict[str, str], str]:
        match = re.match(r"^---\s*\n([\s\S]*?)\n---\s*\n([\s\S]*)$", raw)
        if not match:
            return {}, raw
        header, body = match.group(1), match.group(2)
        meta: dict[str, str] = {}
        for line in header.splitlines():
            if ":" in line:
                key, val = line.split(":", 1)
                meta[key.strip()] = val.strip().strip('"').strip("'")
        return meta, body


StageUpdateCallback = Callable[[dict[str, Any]], Awaitable[None]]


@dataclass
class AgentContext:
    """Contexto compartilhado entre agentes durante um ciclo de produção."""

    project_id: str
    project_title: str
    visual_style: str
    aspect_ratio: str
    skills: dict[str, SkillDefinition]
    model_override: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)
    on_stage_update: StageUpdateCallback | None = None


@dataclass
class AgentResult:
    """Resultado padronizado de execução de um agente."""

    agent_slug: str
    status: str
    data: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


class BaseAgent(ABC):
    """Contrato comum para os 7 agentes do IRA FLOW."""

    order: int
    slug: str
    name: str
    role: str
    skills_used: tuple[str, ...] = ()

    @abstractmethod
    async def run(self, context: AgentContext, payload: dict[str, Any]) -> AgentResult:
        """Executa a responsabilidade do agente de forma desacoplada."""
