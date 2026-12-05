"""Testes de carregamento das 3 Skills cinematográficas em .agents/skills/."""

from __future__ import annotations

from app.agents.base import SkillLoader
from app.core.config import PROJECT_ROOT


def test_load_three_cinematic_skills():
    loader = SkillLoader(PROJECT_ROOT / ".agents" / "skills")
    skills = loader.load_all()

    assert set(skills.keys()) == {
        "cinematic-direction",
        "cinematic-realism",
        "visual-continuity",
    }
    assert "Character Bible" in skills["visual-continuity"].content
    assert "Environment Bible" in skills["visual-continuity"].content
    assert "plastic skin" in skills["cinematic-realism"].content
    assert "shot_type" in skills["cinematic-direction"].content


def test_skills_and_agents_endpoints(test_env):
    client, _settings, _session = test_env

    skills_resp = client.get("/api/v1/skills")
    assert skills_resp.status_code == 200
    assert len(skills_resp.json()) == 3

    agents_resp = client.get("/api/v1/agents")
    assert agents_resp.status_code == 200
    agents = agents_resp.json()
    assert len(agents) == 7
    assert agents[0]["name"] == "Script Analyst"
    assert agents[-1]["name"] == "Production Manager"
