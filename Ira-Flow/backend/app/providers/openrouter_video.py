"""Adaptador OpenRouter Video API (/api/v1/videos) preparado para fase pós-MVP 0.1."""

from __future__ import annotations

from typing import Any

import httpx

from app.core.config import Settings
from app.core.exceptions import ConfigurationError, ProviderError
from app.providers.video_base import (
    VideoGenerationRequest,
    VideoProvider,
    VideoProviderCapabilities,
)


class OpenRouterVideoProvider(VideoProvider):
    """
    Implementação de contrato para OpenRouter Asynchronous Video Generation API.

    Fluxo oficial documentado:
    - GET  /api/v1/videos/models -> descoberta de modelos, durações e resoluções válidas
    - POST /api/v1/videos        -> submissão assíncrona (202 Accepted)
    - GET  /api/v1/videos/{id}   -> polling de status
    - GET  /api/v1/videos/{id}/content -> download do MP4 gerado

    No MVP 0.1, este adaptador constrói payloads validados e permite consulta
    de catálogo, bloqueando explicitamente o disparo pago/real até ativação
    formal na Etapa de Produção Audiovisual (pós-MVP 0.1).
    """

    provider_slug = "openrouter-video"
    display_name = "OpenRouter Video API"
    capabilities = VideoProviderCapabilities(
        supports_text_to_video=True,
        supports_image_to_video=True,
        supports_audio_generation=True,
        supported_aspect_ratios=("16:9", "9:16", "1:1"),
        supported_resolutions=("720p", "1080p"),
        min_duration_seconds=4,
        max_duration_seconds=8,
        async_polling_required=True,
        extra_notes={
            "lifecycle": "submit -> poll (10-30s) -> download MP4",
            "discovery_endpoint": "/api/v1/videos/models",
            "mvp_01_status": "Contrato mapeado; execução bloqueada até validação do provedor.",
        },
    )

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def list_models(self) -> list[dict[str, Any]]:
        if not self.settings.OPENROUTER_API_KEY:
            raise ConfigurationError(
                "OPENROUTER_API_KEY não configurada para consultar modelos de vídeo.",
                code="OPENROUTER_NOT_CONFIGURED",
            )
        url = f"{self.settings.OPENROUTER_BASE_URL}/videos/models"
        headers = {"Authorization": f"Bearer {self.settings.OPENROUTER_API_KEY}"}
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(url, headers=headers)
        if resp.status_code >= 400:
            raise ProviderError(
                f"Falha ao consultar modelos de vídeo no OpenRouter (HTTP {resp.status_code})."
            )
        data = resp.json()
        return data.get("data", data) if isinstance(data, dict) else []

    def build_request_payload(self, request: VideoGenerationRequest) -> dict[str, Any]:
        duration = max(
            self.capabilities.min_duration_seconds,
            min(request.duration_seconds, self.capabilities.max_duration_seconds),
        )
        payload: dict[str, Any] = {
            "model": request.model,
            "prompt": request.prompt,
            "duration": duration,
            "aspect_ratio": request.aspect_ratio,
            "resolution": request.resolution,
            "generate_audio": request.generate_audio,
        }
        if request.negative_prompt:
            payload["negative_prompt"] = request.negative_prompt
        if request.reference_image_paths:
            payload["frame_images"] = [
                {"frame_type": "first_frame", "image_url": request.reference_image_paths[0]}
            ]
        return payload

    async def submit_job(self, request: VideoGenerationRequest) -> dict[str, Any]:
        raise ConfigurationError(
            "A execução real de geração de vídeo via OpenRouter Video API está bloqueada no MVP 0.1. "
            "Use `Preparar Geração` para validar e enfileirar o payload técnico sem simular vídeo.",
            code="VIDEO_PROVIDER_EXECUTION_DISABLED_MVP01",
            status_code=501,
        )

    async def poll_job(self, external_job_id: str) -> dict[str, Any]:
        raise ConfigurationError(
            "Polling de vídeo não ativo no MVP 0.1.",
            code="VIDEO_PROVIDER_EXECUTION_DISABLED_MVP01",
            status_code=501,
        )

    async def download_content(self, external_job_id: str) -> bytes:
        raise ConfigurationError(
            "Download de vídeo não ativo no MVP 0.1.",
            code="VIDEO_PROVIDER_EXECUTION_DISABLED_MVP01",
            status_code=501,
        )
