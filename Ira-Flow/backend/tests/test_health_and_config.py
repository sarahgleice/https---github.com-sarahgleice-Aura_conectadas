"""Testes de saúde, configuração e erro honesto quando OpenRouter não está configurado."""

from __future__ import annotations


def test_health_and_system_status(test_env):
    client, _settings, _session = test_env

    health = client.get("/api/v1/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    status = client.get("/api/v1/system/status")
    assert status.status_code == 200
    payload = status.json()
    assert payload["openrouter_configured"] is False
    assert payload["skills_loaded"] == 3
    assert payload["video_generation_mode"] == "preparation_only_mvp_01"


def test_analyze_without_openrouter_key_returns_clear_503(test_env):
    client, _settings, _session = test_env

    proj = client.post("/api/v1/projects", json={"title": "Curta Noturno"}).json()
    script = client.post(
        "/api/v1/scripts",
        json={
            "project_id": proj["id"],
            "title": "Cena Piloto",
            "raw_content": "INT. ESTAÇÃO DE TREM - NOITE. Clara observa o relógio enquanto a chuva cai.",
        },
    ).json()

    resp = client.post(f"/api/v1/scripts/{script['id']}/analyze")
    assert resp.status_code == 503
    data = resp.json()
    assert data["code"] == "OPENROUTER_NOT_CONFIGURED"
    assert "OPENROUTER_API_KEY" in data["detail"]

    # Verifica se erro ficou persistido no roteiro para permitir reprocessamento
    refetched = client.get(f"/api/v1/scripts/{script['id']}").json()
    assert refetched["status"] == "failed"
    assert refetched["last_error"]
