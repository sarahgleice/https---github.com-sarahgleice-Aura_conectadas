"""Interface intercambiável para provedores de geração de vídeo."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class VideoProviderCapabilities:
    """Capacidades declaradas por um provedor de geração audiovisual."""

    supports_text_to_video: bool = True
    supports_image_to_video: bool = False
    supports_audio_generation: bool = False
    supported_aspect_ratios: tuple[str, ...] = ("16:9", "9:16")
    supported_resolutions: tuple[str, ...] = ("720p", "1080p")
    min_duration_seconds: int = 4
    max_duration_seconds: int = 8
    async_polling_required: bool = True
    extra_notes: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class VideoGenerationRequest:
    """Contrato padronizado de solicitação de vídeo entre o IRA FLOW e provedores."""

    prompt: str
    negative_prompt: str | None
    model: str
    duration_seconds: int
    aspect_ratio: str = "16:9"
    resolution: str = "720p"
    generate_audio: bool = False
    reference_image_paths: list[str] = field(default_factory=list)


class VideoProvider(ABC):
    """Contrato abstrato de provedor de vídeo desacoplado."""

    provider_slug: str
    display_name: str
    capabilities: VideoProviderCapabilities

    @abstractmethod
    async def list_models(self) -> list[dict[str, Any]]:
        """Lista modelos de vídeo disponíveis e seus parâmetros suportados."""

    @abstractmethod
    def build_request_payload(self, request: VideoGenerationRequest) -> dict[str, Any]:
        """Constrói o payload técnico específico do provedor sem disparar geração."""

    @abstractmethod
    async def submit_job(self, request: VideoGenerationRequest) -> dict[str, Any]:
        """Envia job assíncrono para o provedor externo."""

    @abstractmethod
    async def poll_job(self, external_job_id: str) -> dict[str, Any]:
        """Consulta status de execução do job no provedor externo."""

    @abstractmethod
    async def download_content(self, external_job_id: str) -> bytes:
        """Baixa o binário de vídeo finalizado após status completed."""
