"""Testes do pipeline completo de 6 agentes, OpenRouter retries/erros e proteção da Memória Visual."""

from __future__ import annotations

import json

import httpx
import pytest

from app.core.config import Settings
from app.core.exceptions import ProviderError
from app.models.bible import Character, Environment
from app.models.project import AnalysisRun, Project, ProjectMemory
from app.models.script import Script
from app.providers.openrouter_llm import OpenRouterLLMProvider
from app.schemas.project import ProjectMemoryApproveRequest
from app.schemas.script import ScriptAnalyzeRequest
from app.services.planning_service import PlanningService
from app.services.project_service import ProjectService
from app.services.scene_service import SceneService
from app.core.storage import LocalStorageService


def _build_4_stage_mock_handler(rate_limit_once: bool = False):
    state = {"llm_calls": 0, "did_429": False}

    async def handler(_request: httpx.Request) -> httpx.Response:
        if rate_limit_once and not state["did_429"]:
            state["did_429"] = True
            return httpx.Response(
                429,
                headers={"Retry-After": "0"},
                json={"error": {"code": 429, "message": "Rate limit", "metadata": {"limit_source": "upstream_provider"}}},
            )

        state["llm_calls"] += 1
        n = state["llm_calls"]

        if n == 1:
            # 1. Script Analyst
            content = {
                "logline": "Em uma noite chuvosa, Clara aguarda a última travessia de balsa.",
                "narrative_structure": "Dois atos curtos: espera externa e travessia introspectiva.",
                "conflicts_and_objectives": ["Clara precisa embarcar antes da última balsa partir."],
                "tone_and_mood": "Melancólico, realista e silencioso",
                "visual_themes": ["isolamento", "chuva noturna", "luz âmbar"],
                "suggested_color_palette": ["Cinza ardósia", "Âmbar sódio", "Azul noturno"],
                "characters": [
                    {
                        "name": "Clara",
                        "role": "Protagonista",
                        "is_protagonist": True,
                        "apparent_age": "30 anos",
                        "physical_description": "Mulher de traços firmes, pele clara com gotas de chuva",
                        "hair_description": "Cabelo castanho preso em coque baixo úmido",
                        "wardrobe": "Casaco de lã cinza escuro abotoado",
                        "accessories": "Bolsa de couro marrom a tiracolo",
                        "personality_notes": "Observadora e contida",
                        "explicit_facts": ["Usa casaco de lã cinza", "Está no cais sob chuva"],
                        "inferences": ["Postura reservada sugere tensão emocional"],
                    }
                ],
                "environments": [
                    {
                        "name": "Cais do Porto",
                        "location_type": "EXT",
                        "description": "Plataforma de concreto molhado com amarrações de ferro",
                        "architecture_style": "Portuário industrial gasto",
                        "key_props": "Poste de luz âmbar, banco metálico",
                        "lighting_notes": "Luz única de poste de sódio com reflexos no asfalto",
                        "time_of_day": "Noite",
                        "weather_atmosphere": "Chuva fina contínua",
                        "color_palette": "Cinza e âmbar",
                        "explicit_facts": ["Chove fino", "Poste de sódio ilumina o cais"],
                        "inferences": ["Superfície úmida cria reflexos especulares"],
                    },
                    {
                        "name": "Cabine da Balsa",
                        "location_type": "INT",
                        "description": "Cabine estreita com bancos de vinil e janelas grandes",
                        "architecture_style": "Naval utilitário",
                        "key_props": "Vidro embaçado, luminária fria de teto",
                        "lighting_notes": "Fluorescente suave de teto + reflexo externo",
                        "time_of_day": "Noite",
                        "weather_atmosphere": "Silêncio e vibração do motor",
                        "color_palette": "Verde-azulado e cinza",
                        "explicit_facts": ["Janela embaçada", "Observa água escura"],
                        "inferences": ["Contraste entre luz fria interna e exterior escuro"],
                    },
                ],
                "important_objects": [
                    {
                        "name": "Carta molhada",
                        "description": "Envelope de papel dobrado com bordas úmidas",
                        "narrative_significance": "Motivação da viagem noturna",
                        "location_or_owner": "Clara",
                    }
                ],
                "events_and_actions": [
                    "Clara espera no cais sob chuva.",
                    "Clara embarca e observa a água pela janela.",
                ],
                "time_and_space_shifts": ["Transição espacial do Cais do Porto para a Cabine da Balsa à noite."],
                "explicit_facts": ["Noite chuvosa", "Clara usa casaco de lã cinza"],
                "inferences": ["Atmosfera de partida definitiva"],
                "narrative_beats": [
                    {
                        "beat_number": 1,
                        "title": "Espera no Cais",
                        "location_name": "Cais do Porto",
                        "time_of_day": "Noite",
                        "characters_involved": ["Clara"],
                        "dramatic_purpose": "Estabelecer solidão e atmosfera",
                        "summary": "Clara aguarda sob a chuva na ponta do cais.",
                        "original_script_excerpt": "EXT. CAIS DO PORTO - NOITE. Chove fino.",
                    },
                    {
                        "beat_number": 2,
                        "title": "Travessia na Cabine",
                        "location_name": "Cabine da Balsa",
                        "time_of_day": "Noite",
                        "characters_involved": ["Clara"],
                        "dramatic_purpose": "Interiorizar a partida",
                        "summary": "Clara acompanha as luzes da margem pela janela.",
                        "original_script_excerpt": "INT. CABINE DA BALSA - NOITE. Clara observa a água escura.",
                    },
                ],
            }
        elif n == 2:
            # 2. Creative Director
            content = {
                "narrative_intent": "Retratar o peso silencioso de uma despedida noturna.",
                "aesthetic_proposal": "Naturalismo fotográfico 35mm de baixo contraste controlado.",
                "visual_language": "Planos contidos, foco seletivo orgânico e luz motivada prática.",
                "cinematic_tone": "Intimista, melancólico e tátil",
                "descriptive_visual_references": [
                    "Reflexos âmbar de sódio sobre concreto molhado",
                    "Vidros embaçados filtrando luzes portuárias distantes",
                ],
                "aesthetic_unity_rules": [
                    "Manter temperatura fria na cabine contrastando com âmbar externo."
                ],
                "color_palette": ["Cinza ardósia", "Âmbar sódio", "Azul petróleo"],
                "lighting_bible": "Fontes práticas motivadas sem luz de preenchimento artificial.",
                "camera_language": "Prime 35mm e 50mm com movimentos lentos e peso real.",
            }
        elif n == 3:
            # 3. Scene Architect
            content = {
                "scenes": [
                    {
                        "scene_number": 1,
                        "title": "Espera sob o Poste",
                        "slugline": "EXT. CAIS DO PORTO - NOITE",
                        "narrative_context": "Clara aguarda na plataforma molhada antes do embarque.",
                        "original_script_excerpt": "EXT. CAIS DO PORTO - NOITE. Chove fino. Clara (30)...",
                        "scene_start_cue": "Abertura no poste iluminando a garoa sobre o cais.",
                        "scene_end_cue": "Clara ergue o rosto ao ouvir a sirene da balsa.",
                        "location": "Cais do Porto",
                        "time_of_day": "Noite",
                        "environment_name": "Cais do Porto",
                        "character_names": ["Clara"],
                        "important_objects": ["Carta molhada"],
                        "ordered_actions": ["Clara ajusta a gola do casaco.", "Observa a água escura."],
                        "action": "Clara ajusta a gola do casaco enquanto observa o canal escuro.",
                        "emotional_tone": "Expectativa contida",
                        "estimated_duration": 6,
                        "transition_in": "fade-in",
                        "transition_out": "cut",
                        "continuity_notes": "Abertura sob chuva fina.",
                    },
                    {
                        "scene_number": 2,
                        "title": "Olhar pela Janela",
                        "slugline": "INT. CABINE DA BALSA - NOITE",
                        "narrative_context": "Já embarcada, Clara acompanha o afastamento da margem.",
                        "original_script_excerpt": "INT. CABINE DA BALSA - NOITE. Clara observa a água escura...",
                        "scene_start_cue": "Corte para o interior da cabine com o vidro embaçado.",
                        "scene_end_cue": "As luzes do cais desaparecem na neblina.",
                        "location": "Cabine da Balsa",
                        "time_of_day": "Noite",
                        "environment_name": "Cabine da Balsa",
                        "character_names": ["Clara"],
                        "important_objects": ["Carta molhada"],
                        "ordered_actions": ["Clara apoia a mão no vidro.", "Observa a água escura."],
                        "action": "Clara apoia a mão no vidro embaçado observando as luzes distantes.",
                        "emotional_tone": "Melancolia silenciosa",
                        "estimated_duration": 5,
                        "transition_in": "cut",
                        "transition_out": "cut",
                        "continuity_notes": "Casaco de lã cinza permanece úmido nos ombros.",
                    },
                ]
            }
        else:
            # 4. Cinematographer
            content = {
                "scenes": [
                    {
                        "scene_number": 1,
                        "shot_type": "WS",
                        "framing": "Plano geral com headroom amplo mostrando o poste e o cais molhado.",
                        "camera_angle": "eye-level",
                        "lens": "35mm cinema prime",
                        "depth_of_field": "f/2.8 com fundo portuário suavemente desfocado",
                        "lighting": "Luz motivada de poste de sódio vinda de cima à esquerda.",
                        "color_temperature": "3200K âmbar prático contra 5600K noturno",
                        "color_palette": "Cinza ardósia e âmbar sódio",
                        "camera_movement": "slow push-in",
                        "composition": "Clara no terço direito deixando espaço negativo sobre a água.",
                        "atmosphere": "Chuva fina noturna e neblina leve sobre a água.",
                        "visual_action": "Clara ajusta a gola do casaco enquanto olha o canal.",
                        "visual_description": "Asfalto molhado reflete o cone de luz âmbar sob chuva fina.",
                        "character_blocking": "Clara no terço direito, de perfil para a água.",
                        "secondary_actions": "Garoa formando ondulações nas poças.",
                        "estimated_duration": 6,
                    },
                    {
                        "scene_number": 2,
                        "shot_type": "MCU",
                        "framing": "Plano médio próximo enquadrando Clara junto à janela à esquerda.",
                        "camera_angle": "eye-level",
                        "lens": "50mm cinema prime",
                        "depth_of_field": "f/2.0 foco cravado nos olhos e gotas no vidro",
                        "lighting": "Fluorescente suave fria de teto com reflexos âmbar no vidro.",
                        "color_temperature": "4800K cabine fria",
                        "color_palette": "Azul petróleo e cinza",
                        "camera_movement": "handheld subtle",
                        "composition": "Clara à esquerda olhando através do vidro em direção à direita.",
                        "atmosphere": "Silêncio e vibração constante do motor.",
                        "visual_action": "Clara apoia a mão no vidro embaçado.",
                        "visual_description": "Gotas escorrem pela janela embaçada diante do rosto contido de Clara.",
                        "character_blocking": "Sentada junto à janela à esquerda.",
                        "secondary_actions": "Vibração sutil do vidro.",
                        "estimated_duration": 5,
                    },
                ]
            }

        return httpx.Response(
            200,
            json={
                "model": "google/gemini-2.5-flash",
                "choices": [{"message": {"content": json.dumps(content, ensure_ascii=False)}}],
                "usage": {"total_tokens": 500},
            },
        )

    return handler


@pytest.mark.asyncio
async def test_full_6_agent_pipeline_and_retry_and_memory_protection(test_env):
    client, _settings, SessionLocal = test_env

    db = SessionLocal()
    project = Project(
        title="A Última Balsa",
        slug="a-ultima-balsa",
        visual_style="Realismo 35mm noturno",
        aspect_ratio="16:9",
    )
    other_project = Project(
        title="Outro Projeto Isolado",
        slug="outro-projeto-isolado",
        visual_style="Documentário diurno",
        aspect_ratio="16:9",
    )
    db.add_all([project, other_project])
    db.flush()

    # Pré-cadastrar personagem aprovado no projeto 1 (NÃO pode ser sobrescrito!)
    approved_char = Character(
        project_id=project.id,
        name="Clara",
        role="Protagonista",
        apparent_age="30 anos",
        physical_description="DESCRIÇÃO CANÔNICA APROVADA PELO DIRETOR",
        wardrobe="Sobretudo cinza aprovado",
        is_approved=True,
        version=1,
    )
    db.add(approved_char)

    # Pré-cadastrar memória aprovada no projeto 2 para garantir isolamento
    other_memory = ProjectMemory(
        project_id=other_project.id,
        creative_direction="Direção isolada do outro projeto",
        aesthetic_approved=True,
        version=1,
    )
    db.add(other_memory)

    script = Script(
        project_id=project.id,
        title="Roteiro Base",
        version=1,
        language="pt-BR",
        raw_content=(
            "EXT. CAIS DO PORTO - NOITE. Chove fino. Clara (30), casaco de lã cinza, "
            "segura uma carta molhada esperando na plataforma iluminada por um poste de sódio. "
            "INT. CABINE DA BALSA - NOITE. Clara observa a água escura pela janela embaçada."
        ),
    )
    db.add(script)
    db.commit()
    project_id = project.id
    other_project_id = other_project.id
    script_id = script.id

    configured_settings = Settings(
        APP_ENV="test",
        OPENROUTER_API_KEY="sk-or-v1-test-key",
        OPENROUTER_DEFAULT_MODEL="google/gemini-2.5-flash",
        OPENROUTER_MAX_RETRIES=2,
        OPENROUTER_RETRY_BASE_DELAY=0.0,
    )
    provider = OpenRouterLLMProvider(
        configured_settings,
        transport=httpx.MockTransport(_build_4_stage_mock_handler(rate_limit_once=True)),
    )

    try:
        result = await PlanningService(db, configured_settings, llm_provider=provider).analyze_script(
            script_id, ScriptAnalyzeRequest()
        )
        assert result.scenes_created == 2
        assert result.total_tokens == 2000  # 4 chamadas LLM * 500 tokens
        assert len(result.stages) == 6
        assert result.agents_executed == [
            "Script Analyst",
            "Creative Director",
            "Scene Architect",
            "Visual Supervisor",
            "Cinematographer",
            "Prompt Engineer",
        ]
        assert len(result.important_objects) == 1
        assert result.important_objects[0]["name"] == "Carta molhada"

        # Verificar todos os campos do Storyboard MVP 0.2
        scenes = SceneService(db).list_scenes(project_id=project_id)
        assert len(scenes) == 2
        s1 = scenes[0]
        assert s1.location == "Cais do Porto"
        assert s1.time_of_day == "Noite"
        assert s1.emotional_tone == "Expectativa contida"
        assert s1.framing
        assert s1.depth_of_field
        assert s1.composition
        assert s1.color_temperature
        assert s1.color_palette
        assert s1.visual_description
        assert s1.original_script_excerpt
        assert s1.structured_prompt is not None
        assert set(s1.structured_prompt.keys()) == {
            "main_prompt",
            "visual_description",
            "characters",
            "environment",
            "action",
            "camera",
            "lighting",
            "movement",
            "continuity",
            "negative_constraints",
        }
        assert "plastic skin" in (s1.negative_prompt or "")
        # Clara estava aprovada, então aparece em confirmed_traits!
        assert any("Clara" in t for t in s1.confirmed_traits)

        # Garantir que personagem aprovado NÃO foi sobrescrito pela IA
        db.refresh(approved_char)
        assert approved_char.physical_description == "DESCRIÇÃO CANÔNICA APROVADA PELO DIRETOR"

        # Aprovar direção estética na Memória Visual e reanalisar: NÃO deve sobrescrever!
        storage = LocalStorageService(configured_settings.resolved_storage_path())
        mem = ProjectService(db, storage).approve_memory(
            project_id,
            ProjectMemoryApproveRequest(approved=True, decision_note="Aprovado"),
        )
        assert mem.aesthetic_approved is True
        locked_direction = mem.creative_direction

        # Segunda execução com outra direção retornada pelo LLM
        mem.creative_direction = "ESTÉTICA APROVADA IMUTÁVEL"
        db.commit()

        provider2 = OpenRouterLLMProvider(
            configured_settings,
            transport=httpx.MockTransport(_build_4_stage_mock_handler(rate_limit_once=False)),
        )
        await PlanningService(db, configured_settings, llm_provider=provider2).analyze_script(
            script_id, ScriptAnalyzeRequest()
        )
        db.refresh(mem)
        assert mem.creative_direction == "ESTÉTICA APROVADA IMUTÁVEL"

        # Garantir isolamento entre projetos
        other_mem = (
            db.query(ProjectMemory)
            .filter(ProjectMemory.project_id == other_project_id)
            .first()
        )
        assert other_mem is not None
        assert other_mem.creative_direction == "Direção isolada do outro projeto"
        assert other_mem.character_identities == []

        # Garantir AnalysisRun persistido
        run = db.query(AnalysisRun).filter(AnalysisRun.id == result.analysis_run_id).first()
        assert run is not None
        assert run.status == "completed"
        assert run.progress_percent == 100
    finally:
        db.close()


@pytest.mark.asyncio
async def test_openrouter_403_budget_error_marks_script_and_run_failed(test_env):
    _client, _settings, SessionLocal = test_env

    db = SessionLocal()
    project = Project(title="Teste Erro 403", slug="teste-erro-403")
    db.add(project)
    db.flush()
    script = Script(
        project_id=project.id,
        title="Roteiro Erro",
        version=1,
        language="pt-BR",
        raw_content="EXT. RUA - DIA. Pedro caminha apressado pela calçada.",
    )
    db.add(script)
    db.commit()
    script_id = script.id

    async def err_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            403,
            json={"error": {"code": 403, "message": "Key spending limit exceeded"}},
        )

    bad_settings = Settings(
        APP_ENV="test",
        OPENROUTER_API_KEY="sk-or-limit",
        OPENROUTER_MAX_RETRIES=0,
    )
    provider = OpenRouterLLMProvider(bad_settings, transport=httpx.MockTransport(err_handler))

    try:
        with pytest.raises(ProviderError) as exc_info:
            await PlanningService(db, bad_settings, llm_provider=provider).analyze_script(
                script_id, ScriptAnalyzeRequest()
            )
        assert exc_info.value.code == "OPENROUTER_BUDGET_LIMIT"

        failed_script = db.query(Script).filter(Script.id == script_id).first()
        assert failed_script is not None
        assert failed_script.status == "failed"
        assert "403" in (failed_script.last_error or "")

        failed_run = db.query(AnalysisRun).filter(AnalysisRun.script_id == script_id).first()
        assert failed_run is not None
        assert failed_run.status == "failed"
        assert failed_run.error_code == "OPENROUTER_BUDGET_LIMIT"
    finally:
        db.close()
