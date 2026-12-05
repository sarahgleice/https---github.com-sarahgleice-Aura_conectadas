"""Agente 04: Visual Supervisor — audita Bíblias, preserva traços aprovados e separa inferências."""

from __future__ import annotations

from typing import Any

from app.agents.base import AgentContext, AgentResult, BaseAgent


class VisualSupervisorAgent(BaseAgent):
    """Consulta Character/Environment Bible, aplica visual-continuity e separa traços confirmados vs indefinidos."""

    order = 4
    slug = "visual_supervisor"
    name = "Visual Supervisor"
    role = (
        "Consulta Character Bible e Environment Bible, aplica regras de continuidade, "
        "identifica inconsistências e separa traços confirmados de características indefinidas."
    )
    skills_used = ("visual-continuity",)

    async def run(self, context: AgentContext, payload: dict[str, Any]) -> AgentResult:
        scenes: list[dict[str, Any]] = payload.get("scenes", [])
        characters_list: list[dict[str, Any]] = payload.get("characters", [])
        environments_list: list[dict[str, Any]] = payload.get("environments", [])
        approved_char_names: set[str] = {
            n.strip().lower() for n in payload.get("approved_character_names", [])
        }
        approved_env_names: set[str] = {
            n.strip().lower() for n in payload.get("approved_environment_names", [])
        }

        characters_by_name: dict[str, dict[str, Any]] = {
            c["name"].strip().lower(): c for c in characters_list if c.get("name")
        }
        environments_by_name: dict[str, dict[str, Any]] = {
            e["name"].strip().lower(): e for e in environments_list if e.get("name")
        }

        all_warnings: list[str] = []
        supervised_scenes: list[dict[str, Any]] = []
        previous_time: str | None = None

        for scene in scenes:
            updated = dict(scene)
            scene_warnings: list[str] = []
            confirmed_traits: list[str] = []
            undefined_traits: list[str] = []
            scene_num = updated.get("scene_number", "?")

            # 1. Auditoria da Environment Bible
            env_name = (updated.get("environment_name") or updated.get("location") or "").strip().lower()
            matched_env = environments_by_name.get(env_name)
            if not matched_env and env_name:
                for key, env_obj in environments_by_name.items():
                    if env_name in key or key in env_name:
                        matched_env = env_obj
                        break

            if not matched_env:
                msg = (
                    f"Cena {scene_num}: ambiente '{updated.get('environment_name') or updated.get('location') or 'não definido'}' "
                    "sem registro correspondente na Environment Bible."
                )
                scene_warnings.append(msg)
                undefined_traits.append("Ambiente ainda não cadastrado na Environment Bible.")
            else:
                canonical_env_name = matched_env["name"]
                is_env_approved = bool(matched_env.get("is_approved")) or (
                    canonical_env_name.strip().lower() in approved_env_names
                )
                if is_env_approved:
                    confirmed_traits.append(
                        f"Ambiente aprovado '{canonical_env_name}': {matched_env.get('description', '')}"
                    )
                else:
                    undefined_traits.append(
                        f"Ambiente '{canonical_env_name}' ainda é rascunho na Environment Bible (aguarda aprovação)."
                    )

                if not matched_env.get("lighting_notes"):
                    undefined_traits.append(
                        f"Iluminação base do ambiente '{canonical_env_name}' não especificada."
                    )

                current_time = (updated.get("time_of_day") or matched_env.get("time_of_day") or "").strip()
                if (
                    previous_time
                    and current_time
                    and previous_time.lower() != current_time.lower()
                    and not updated.get("continuity_notes")
                ):
                    scene_warnings.append(
                        f"Cena {scene_num}: mudança de horário ({previous_time} → {current_time}) sem nota explícita de transição temporal."
                    )
                if current_time:
                    previous_time = current_time

            # 2. Auditoria da Character Bible
            char_names = updated.get("character_names") or []
            for cname in char_names:
                key = cname.strip().lower()
                char_obj = characters_by_name.get(key)
                if not char_obj:
                    scene_warnings.append(
                        f"Cena {scene_num}: personagem '{cname}' não encontrado na Character Bible."
                    )
                    undefined_traits.append(f"Personagem '{cname}' sem ficha na Character Bible.")
                else:
                    is_char_approved = bool(char_obj.get("is_approved")) or (key in approved_char_names)
                    if is_char_approved:
                        confirmed_traits.append(
                            f"Personagem aprovado '{char_obj['name']}': {char_obj.get('physical_description', '')} | Vestuário: {char_obj.get('wardrobe', 'não definido')}"
                        )
                    else:
                        undefined_traits.append(
                            f"Personagem '{char_obj['name']}' extraído por inferência/rascunho (aguarda aprovação na Character Bible)."
                        )

                    if not char_obj.get("wardrobe"):
                        undefined_traits.append(
                            f"Vestuário de '{char_obj['name']}' não especificado no roteiro."
                        )
                    if not char_obj.get("physical_description"):
                        scene_warnings.append(
                            f"Cena {scene_num}: personagem '{char_obj['name']}' sem descrição física mínima."
                        )

            applied = list(updated.get("applied_skills") or [])
            if "visual-continuity" in context.skills and "visual-continuity" not in applied:
                applied.append("visual-continuity")

            updated["applied_skills"] = applied
            updated["continuity_warnings"] = scene_warnings
            updated["confirmed_traits"] = confirmed_traits
            updated["undefined_traits"] = undefined_traits
            updated["continuity_status"] = "warning" if scene_warnings else "verified"
            all_warnings.extend(scene_warnings)
            supervised_scenes.append(updated)

        return AgentResult(
            agent_slug=self.slug,
            status="completed",
            data={"scenes": supervised_scenes},
            warnings=all_warnings,
        )
