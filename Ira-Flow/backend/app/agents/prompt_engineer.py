"""Agente 06: Prompt Engineer — compila prompts estruturados universais e previews de provedor."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from app.agents.base import AgentContext, AgentResult, BaseAgent, SkillLoader


class StructuredPromptSpec(BaseModel):
    """Formato universal estruturado e agnóstico a provedor para uma cena cinematográfica."""

    main_prompt: str
    visual_description: str
    characters: str
    environment: str
    action: str
    camera: str
    lighting: str
    movement: str
    continuity: str
    negative_constraints: str


class PromptEngineerAgent(BaseAgent):
    """Converte especificações cinematográficas e bibles visuais em formato universal + adaptador."""

    order = 6
    slug = "prompt_engineer"
    name = "Prompt Engineer"
    role = (
        "Converte especificações aprovadas em prompts estruturados universais "
        "(prompt principal, personagens, ambiente, ação, câmera, iluminação, movimento, continuidade e restrições)."
    )
    skills_used = ("cinematic-realism", "visual-continuity", "cinematic-direction")

    def compile_scene_prompt(
        self,
        *,
        scene: dict[str, Any],
        characters: list[dict[str, Any]],
        environments: list[dict[str, Any]],
        visual_style: str,
        aspect_ratio: str,
        negative_constraints: str | None = None,
    ) -> dict[str, Any]:
        """Compilação universal estruturada + preview separado para provedor de vídeo."""
        char_segments: list[str] = []
        for ch in characters:
            details = [ch.get("name", "")]
            if ch.get("apparent_age"):
                details.append(f"idade aparente {ch['apparent_age']}")
            if ch.get("physical_description"):
                details.append(ch["physical_description"])
            if ch.get("hair_description"):
                details.append(f"cabelo: {ch['hair_description']}")
            if ch.get("wardrobe"):
                details.append(f"vestuário: {ch['wardrobe']}")
            if ch.get("accessories"):
                details.append(f"acessórios: {ch['accessories']}")
            char_segments.append("; ".join(part for part in details if part))

        env_segments: list[str] = []
        for env in environments:
            parts = [f"{env.get('location_type', 'INT')} - {env.get('name', '')}"]
            if env.get("description"):
                parts.append(env["description"])
            if env.get("architecture_style"):
                parts.append(f"arquitetura: {env['architecture_style']}")
            if env.get("key_props"):
                parts.append(f"objetos-chave: {env['key_props']}")
            if env.get("time_of_day"):
                parts.append(f"horário: {env['time_of_day']}")
            if env.get("weather_atmosphere"):
                parts.append(f"clima: {env['weather_atmosphere']}")
            env_segments.append("; ".join(parts))

        characters_block = (
            " | ".join(char_segments)
            if char_segments
            else "Sem personagens em primeiro plano."
        )
        environment_block = (
            " | ".join(env_segments)
            if env_segments
            else f"{scene.get('location', '')} ({scene.get('time_of_day', '')})".strip()
            or scene.get("slugline", "")
        )
        action_block = " ".join(
            part
            for part in [
                scene.get("main_action") or scene.get("action") or "",
                f"Ações secundárias: {scene['secondary_actions']}"
                if scene.get("secondary_actions")
                else "",
                f"Blocking: {scene['character_blocking']}"
                if scene.get("character_blocking")
                else "",
            ]
            if part
        ).strip()

        camera_block = (
            f"Plano {scene.get('shot_type', 'MS')} | Enquadramento: {scene.get('framing', 'padrão')} | "
            f"Lente: {scene.get('lens', '35mm cinema prime')} | Ângulo: {scene.get('camera_angle', 'eye-level')} | "
            f"Profundidade de campo: {scene.get('depth_of_field', 'f/2.8 natural')} | "
            f"Composição: {scene.get('composition', 'regra dos terços')}"
        )
        lighting_block = (
            f"{scene.get('lighting', 'Iluminação naturalista motivada')} | "
            f"Temperatura de cor: {scene.get('color_temperature', 'equilibrada')} | "
            f"Paleta: {scene.get('color_palette', 'tons naturais')} | "
            f"Atmosfera: {scene.get('atmosphere', '')}"
        ).strip()
        movement_block = scene.get("camera_movement", "static")
        continuity_block = " ".join(
            part
            for part in [
                scene.get("continuity_notes") or "",
                f"Transição entrada: {scene.get('transition_in', 'cut')} | saída: {scene.get('transition_out', 'cut')}",
            ]
            if part
        ).strip()
        visual_desc_block = (
            scene.get("visual_description")
            or scene.get("narrative_context")
            or scene.get("narrative_summary")
            or ""
        )

        constraints = negative_constraints or SkillLoader.extract_negative_constraints({})

        main_prompt = "\n".join(
            [
                f"Estilo Visual: {visual_style} | Tom: {scene.get('emotional_tone', 'realista')}",
                f"Descrição Visual: {visual_desc_block}",
                f"Câmera: {camera_block}",
                f"Movimento: {movement_block}",
                f"Ambiente: {environment_block}",
                f"Personagens: {characters_block}",
                f"Ação: {action_block}",
                f"Iluminação e Atmosfera: {lighting_block}",
                f"Continuidade: {continuity_block}",
                "Realismo (Skill cinematic-realism): fotografia 35mm orgânica, pele e materiais com microtextura real, anatomia e física plausíveis.",
            ]
        )

        structured = StructuredPromptSpec(
            main_prompt=main_prompt,
            visual_description=visual_desc_block,
            characters=characters_block,
            environment=environment_block,
            action=action_block,
            camera=camera_block,
            lighting=lighting_block,
            movement=movement_block,
            continuity=continuity_block,
            negative_constraints=constraints,
        )

        duration = max(4, min(int(scene.get("duration_seconds") or 5), 8))
        # Preview separado por provedor (sem contaminar o structured_prompt universal)
        provider_payload_preview = {
            "provider": "openrouter-video",
            "endpoint": "POST /api/v1/videos",
            "model": "pending-validation",
            "prompt": main_prompt,
            "negative_prompt": constraints,
            "duration": duration,
            "aspect_ratio": aspect_ratio,
            "resolution": "720p",
            "generate_audio": False,
        }

        return {
            "compiled_prompt": main_prompt,
            "negative_prompt": constraints,
            "structured_prompt": structured.model_dump(),
            "provider_payload_preview": provider_payload_preview,
        }

    async def run(self, context: AgentContext, payload: dict[str, Any]) -> AgentResult:
        scenes: list[dict[str, Any]] = payload.get("scenes", [])
        chars_by_name = {
            c["name"].strip().lower(): c for c in payload.get("characters", []) if c.get("name")
        }
        envs_by_name = {
            e["name"].strip().lower(): e for e in payload.get("environments", []) if e.get("name")
        }
        negative_constraints = SkillLoader.extract_negative_constraints(context.skills)

        compiled_scenes: list[dict[str, Any]] = []
        for scene in scenes:
            matched_chars = [
                chars_by_name[name.strip().lower()]
                for name in (scene.get("character_names") or [])
                if name.strip().lower() in chars_by_name
            ]
            env_key = (scene.get("environment_name") or "").strip().lower()
            matched_envs = [envs_by_name[env_key]] if env_key in envs_by_name else []

            compiled = self.compile_scene_prompt(
                scene=scene,
                characters=matched_chars,
                environments=matched_envs,
                visual_style=context.visual_style,
                aspect_ratio=context.aspect_ratio,
                negative_constraints=negative_constraints,
            )
            updated = dict(scene)
            updated.update(compiled)
            applied = list(updated.get("applied_skills") or [])
            for skill_slug in self.skills_used:
                if skill_slug in context.skills and skill_slug not in applied:
                    applied.append(skill_slug)
            updated["applied_skills"] = applied
            compiled_scenes.append(updated)

        return AgentResult(
            agent_slug=self.slug,
            status="completed",
            data={"scenes": compiled_scenes},
        )
