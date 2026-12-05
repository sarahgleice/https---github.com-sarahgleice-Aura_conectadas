"""Testes de edição de cena, rejeição, reinterpretação por IA, aprovação e preparação de geração."""

from __future__ import annotations

import json

import httpx
import pytest

from app.core.config import Settings
from app.models.scene import Scene
from app.providers.openrouter_llm import OpenRouterLLMProvider
from app.schemas.scene import SceneReinterpretRequest
from app.services.planning_service import PlanningService


def test_scene_edit_reject_approve_and_generation_preparation(test_env):
    client, _settings, SessionLocal = test_env

    proj = client.post("/api/v1/projects", json={"title": "Projeto Storyboard"}).json()
    script = client.post(
        "/api/v1/scripts",
        json={
            "project_id": proj["id"],
            "title": "Roteiro 1",
            "raw_content": "INT. OFICINA - DIA. Luz entra pela janela alta iluminando a bancada.",
        },
    ).json()

    db = SessionLocal()
    scene = Scene(
        project_id=proj["id"],
        script_id=script["id"],
        scene_number=1,
        slugline="INT. OFICINA - DIA",
        title="Bancada Iluminada",
        narrative_summary="A luz revela ferramentas antigas sobre a bancada.",
        narrative_context="Início contemplativo na oficina.",
        location="Oficina",
        time_of_day="Dia",
        emotional_tone="Nostálgico",
        shot_type="MS",
        lens="35mm cinema prime",
        camera_angle="eye-level",
        camera_movement="static",
        character_blocking="Sem personagens em quadro.",
        main_action="Poeira suspensa atravessa o feixe de luz natural.",
        lighting="Luz lateral solar dura vinda de janela alta.",
        atmosphere="Silêncio poeirento.",
        duration_seconds=5,
        applied_skills=["cinematic-realism", "cinematic-direction"],
        compiled_prompt="Prompt inicial",
        negative_prompt="plastic skin",
        approval_status="pending_review",
    )
    db.add(scene)
    db.commit()
    scene_id = scene.id
    db.close()

    # Não deve permitir preparar geração antes de aprovar a cena
    blocked = client.post("/api/v1/generations/prepare", json={"scene_id": scene_id})
    assert blocked.status_code == 422

    # Editar parâmetros cinematográficos MVP 0.2 da cena
    edited = client.patch(
        f"/api/v1/scenes/{scene_id}",
        json={
            "shot_type": "MCU",
            "lens": "50mm cinema prime",
            "depth_of_field": "f/2.0 foco seletivo",
            "color_temperature": "5200K luz solar filtrada",
            "duration_seconds": 6,
        },
    )
    assert edited.status_code == 200
    body = edited.json()
    assert body["scene_id"] == scene_id
    assert body["lens"] == "50mm cinema prime"
    assert body["depth_of_field"] == "f/2.0 foco seletivo"
    assert body["estimated_duration"] == 6
    assert body["structured_prompt"] is not None
    assert "50mm cinema prime" in body["generation_prompt"]

    # Testar rejeição pelo diretor
    rejected = client.post(
        f"/api/v1/scenes/{scene_id}/approve",
        json={"action": "reject", "director_notes": "Precisa de maior proximidade."},
    )
    assert rejected.status_code == 200
    assert rejected.json()["approval_status"] == "rejected"

    # Aprovar cena no storyboard
    approved = client.post(
        f"/api/v1/scenes/{scene_id}/approve",
        json={"action": "approve", "director_notes": "Enquadramento aprovado."},
    )
    assert approved.status_code == 200
    assert approved.json()["approval_status"] == "approved"

    # Preparar job de geração (sem simular vídeo gerado!)
    job_resp = client.post(
        "/api/v1/generations/prepare",
        json={
            "scene_id": scene_id,
            "provider_slug": "openrouter-video",
            "target_model": "pending-validation",
            "resolution": "720p",
        },
    )
    assert job_resp.status_code == 201
    job = job_resp.json()
    assert job["status"] == "awaiting_provider"
    assert job["attempt_number"] == 1
    assert job["request_payload"]["duration"] == 6

    # Biblioteca de assets continua vazia (sem vídeos fictícios!)
    assets = client.get("/api/v1/library/assets").json()
    assert assets == []


@pytest.mark.asyncio
async def test_scene_reinterpretation_via_cinematographer(test_env):
    client, _settings, SessionLocal = test_env
    proj = client.post("/api/v1/projects", json={"title": "Reinterpretar Cena"}).json()
    script = client.post(
        "/api/v1/scripts",
        json={
            "project_id": proj["id"],
            "title": "Roteiro",
            "raw_content": "INT. SALA - NOITE. Ana olha para o relógio antigo na parede.",
        },
    ).json()

    db = SessionLocal()
    scene = Scene(
        project_id=proj["id"],
        script_id=script["id"],
        scene_number=1,
        slugline="INT. SALA - NOITE",
        title="O Relógio",
        narrative_summary="Ana observa o relógio.",
        location="Sala",
        time_of_day="Noite",
        emotional_tone="Tenso",
        shot_type="MS",
        lens="35mm",
        camera_angle="eye-level",
        camera_movement="static",
        main_action="Ana observa o relógio.",
        lighting="Luz suave",
        atmosphere="Silenciosa",
        duration_seconds=5,
        approval_status="rejected",
    )
    db.add(scene)
    db.commit()
    scene_id = scene.id

    async def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "model": "google/gemini-2.5-flash",
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "scenes": [
                                        {
                                            "scene_number": 1,
                                            "shot_type": "CU",
                                            "framing": "Close fechado no olhar de Ana com o relógio em bokeh.",
                                            "camera_angle": "eye-level",
                                            "lens": "85mm portrait prime",
                                            "depth_of_field": "f/1.8 rasa",
                                            "lighting": "Abajur quente lateral recortando o rosto.",
                                            "color_temperature": "3000K quente",
                                            "color_palette": "Âmbar e sombras profundas",
                                            "camera_movement": "slow push-in",
                                            "composition": "Olhos no terço superior direito.",
                                            "atmosphere": "Tensão contida noturna.",
                                            "visual_action": "Ana acompanha o ponteiro com respiração suspensa.",
                                            "visual_description": "Close intimista com reflexo do mostrador nos olhos.",
                                            "character_blocking": "Imóvel junto à parede.",
                                            "secondary_actions": "Pêndulo oscilando ao fundo.",
                                            "estimated_duration": 4,
                                        }
                                    ]
                                }
                            )
                        }
                    }
                ],
                "usage": {"total_tokens": 250},
            },
        )

    cfg = Settings(APP_ENV="test", OPENROUTER_API_KEY="sk-or-test")
    provider = OpenRouterLLMProvider(cfg, transport=httpx.MockTransport(handler))
    try:
        updated = await PlanningService(db, cfg, llm_provider=provider).reinterpret_scene(
            scene_id, SceneReinterpretRequest(director_guidance="Usar 85mm intimista")
        )
        assert updated.shot_type == "CU"
        assert updated.lens == "85mm portrait prime"
        assert updated.approval_status == "pending_review"
        assert updated.structured_prompt is not None
        assert "85mm portrait prime" in (updated.generation_prompt or "")
    finally:
        db.close()
