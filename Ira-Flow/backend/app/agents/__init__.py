"""Arquitetura modular de agentes cinematográficos do IRA FLOW."""

from app.agents.base import AgentContext, AgentResult, BaseAgent, SkillDefinition, SkillLoader
from app.agents.cinematographer import CinematographerAgent
from app.agents.creative_director import CreativeDirectorAgent
from app.agents.orchestrator import ProductionPipelineOrchestrator, get_agent_catalog
from app.agents.production_manager import ProductionManagerAgent
from app.agents.prompt_engineer import PromptEngineerAgent
from app.agents.scene_architect import SceneArchitectAgent
from app.agents.script_analyst import ScriptAnalystAgent
from app.agents.visual_supervisor import VisualSupervisorAgent

__all__ = [
    "AgentContext",
    "AgentResult",
    "BaseAgent",
    "SkillDefinition",
    "SkillLoader",
    "ScriptAnalystAgent",
    "CreativeDirectorAgent",
    "SceneArchitectAgent",
    "VisualSupervisorAgent",
    "CinematographerAgent",
    "PromptEngineerAgent",
    "ProductionManagerAgent",
    "ProductionPipelineOrchestrator",
    "get_agent_catalog",
]
