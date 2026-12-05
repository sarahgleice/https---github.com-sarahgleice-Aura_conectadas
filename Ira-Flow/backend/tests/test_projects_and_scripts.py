"""Testes de CRUD de Projetos, Roteiros, Bibles, ProjectMemory e Histórico."""

from __future__ import annotations


def test_project_script_bible_and_history_lifecycle(test_env):
    client, _settings, _session = test_env

    # Dashboard inicialmente zerado
    dash_empty = client.get("/api/v1/dashboard").json()
    assert dash_empty["metrics"]["projects_count"] == 0
    assert dash_empty["recent_projects"] == []

    # Criar projeto
    proj_resp = client.post(
        "/api/v1/projects",
        json={
            "title": "O Farol de Neblina",
            "genre": "Drama",
            "visual_style": "Realismo 35mm melancólico",
            "aspect_ratio": "2.39:1",
        },
    )
    assert proj_resp.status_code == 201
    project = proj_resp.json()

    # Verificar ProjectMemory criada automaticamente
    mem = client.get(f"/api/v1/projects/{project['id']}/memory")
    assert mem.status_code == 200
    assert "cinematic-realism" in mem.json()["active_skills"]

    # Criar Character Bible e Environment Bible
    char = client.post(
        "/api/v1/characters",
        json={
            "project_id": project["id"],
            "name": "Mateus",
            "apparent_age": "45 anos",
            "physical_description": "Rosto marcado pelo vento, barba curta grisalha",
            "wardrobe": "Casaco impermeável amarelo gasto",
            "is_approved": True,
        },
    )
    assert char.status_code == 201
    assert char.json()["is_approved"] is True

    env = client.post(
        "/api/v1/environments",
        json={
            "project_id": project["id"],
            "name": "Casa do Farol",
            "location_type": "INT",
            "description": "Sala circular com paredes de pedra úmida e mesa de madeira",
            "time_of_day": "Amanhecer",
            "is_approved": True,
        },
    )
    assert env.status_code == 201

    # Criar duas versões de roteiro
    s1 = client.post(
        "/api/v1/scripts",
        json={
            "project_id": project["id"],
            "title": "Tratamento 1",
            "raw_content": "INT. CASA DO FAROL - AMANHECER. Mateus acende o lampião sobre a mesa.",
        },
    ).json()
    s2 = client.post(
        "/api/v1/scripts",
        json={
            "project_id": project["id"],
            "title": "Tratamento 2",
            "raw_content": "INT. CASA DO FAROL - AMANHECER. Mateus olha pela janela a neblina densa.",
        },
    ).json()
    assert s1["version"] == 1
    assert s2["version"] == 2

    # Verificar histórico
    history = client.get(f"/api/v1/projects/{project['id']}/history").json()
    assert len(history) >= 5

    # Dashboard atualizado com números reais
    dash = client.get("/api/v1/dashboard").json()
    assert dash["metrics"]["projects_count"] == 1
    assert dash["metrics"]["scripts_count"] == 2
    assert dash["metrics"]["characters_count"] == 1
    assert dash["metrics"]["environments_count"] == 1
