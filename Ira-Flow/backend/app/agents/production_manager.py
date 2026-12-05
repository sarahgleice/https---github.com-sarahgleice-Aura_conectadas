"""Agente 07: Production Manager — valida prontidão e prepara jobs de geração."""

from __future__ import annotations

from typing import Any

from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.core.exceptions import ValidationDomainError
from app.providers.video_base import VideoGenerationRequest, VideoProvider


class ProductionManagerAgent(BaseAgent):
    """Gerencia fila, validação de aprovação, preparação de payloads e reprocessamento."""

    order = 7
    slug = "production_manager"
    name = "Production Manager"
    role = "Controla solicitações, filas, status, erros, reprocessamento e arquivos gerados."
    skills_used = ("cinematic-realism", "visual-continuity", "cinematic-direction")

    def prepare_job_payload(
        self,
        *,
        scene_approval_status: str,
        compiled_prompt: str | None,
        negative_prompt: str | None,
        duration_seconds: int,
        target_model: str,
        aspect_ratio: str,
        resolution: str,
        generate_audio: bool,
        video_provider: VideoProvider,
        reference_paths: list[str] | None = None,
    ) -> dict[str, Any]:
        if scene_approval_status != "approved":
            raise ValidationDomainError(
                "A cena precisa estar aprovada (`approved`) no storyboard antes de preparar a geração."
            )
        if not compiled_prompt:
            raise ValidationDomainError(
                "A cena não possui prompt técnico compilado. Recompile o prompt antes de preparar a geração."
            )

        req = VideoGenerationRequest(
            prompt=compiled_prompt,
            negative_prompt=negative_prompt,
            model=target_model,
            duration_seconds=duration_seconds,
            aspect_ratio=aspect_ratio,
            resolution=resolution,
            generate_audio=generate_audio,
            reference_image_paths=reference_paths or [],
        )
        return video_provider.build_request_payload(req)

    async def run(self, context: AgentContext, payload: dict[str, Any]) -> AgentResult:
        return AgentResult(
            agent_slug=self.slug,
            status="completed",
            data={"queue_mode": "prepared_awaiting_provider"},
        )
