"""Registro de provedores LLM e catálogo inicial de provedores de vídeo."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models.generation import Provider
from app.providers.openrouter_video import OpenRouterVideoProvider
from app.providers.video_base import VideoProvider


def get_video_provider(slug: str, settings: Settings) -> VideoProvider:
    """Resolve adaptador de provedor de vídeo por slug (atualmente OpenRouter Video contrato)."""
    if slug == "openrouter-video":
        return OpenRouterVideoProvider(settings)
    return OpenRouterVideoProvider(settings)


def seed_default_providers(db: Session, settings: Settings) -> None:
    """Popula de forma idempotente o catálogo inicial de provedores avaliados."""
    openrouter_llm_status = "active" if settings.is_openrouter_configured() else "unconfigured"
    openrouter_llm_enabled = settings.is_openrouter_configured()

    catalog = [
        {
            "slug": "openrouter-llm",
            "name": "OpenRouter LLM Gateway",
            "category": "llm",
            "status": openrouter_llm_status,
            "is_enabled": openrouter_llm_enabled,
            "base_url": settings.OPENROUTER_BASE_URL,
            "capabilities": {
                "structured_json": True,
                "default_model": settings.OPENROUTER_DEFAULT_MODEL,
                "used_by": ["Script Analyst", "Scene Architect"],
            },
            "pricing_notes": "Cobrança por token conforme modelo selecionado no OpenRouter.",
            "documentation_url": "https://openrouter.ai/docs",
        },
        {
            "slug": "openrouter-video",
            "name": "OpenRouter Video API",
            "category": "video",
            "status": "awaiting_validation",
            "is_enabled": False,
            "base_url": f"{settings.OPENROUTER_BASE_URL}/videos",
            "capabilities": {
                "async_lifecycle": "POST /videos -> GET /videos/{id} -> GET /videos/{id}/content",
                "model_discovery": "GET /api/v1/videos/models",
                "supports_frame_images": True,
                "supported_resolutions": ["720p", "1080p"],
                "note": "Nem todos os modelos do OpenRouter geram vídeo; consultar output_modalities=video.",
            },
            "pricing_notes": "Cobrança por segundo de vídeo gerado; varia por modelo (Veo, Wan, Seedance).",
            "documentation_url": "https://openrouter.ai/docs/guides/overview/multimodal/video-generation",
        },
        {
            "slug": "runway",
            "name": "Runway Dev API (Gen-4 Turbo / 4.5)",
            "category": "video",
            "status": "planned",
            "is_enabled": False,
            "base_url": "https://api.dev.runwayml.com",
            "capabilities": {
                "supports_image_to_video": True,
                "supports_text_to_video": True,
                "durations": [5, 10],
                "resolutions": ["720p", "1080p"],
            },
            "pricing_notes": "Sistema de créditos (~$0.01/crédito): Gen-4 Turbo ~5 créditos/s (~$0.05/s); Gen-4.5 ~12 créditos/s (~$0.12/s).",
            "documentation_url": "https://docs.dev.runwayml.com/",
        },
        {
            "slug": "kling",
            "name": "Kling AI API",
            "category": "video",
            "status": "planned",
            "is_enabled": False,
            "base_url": None,
            "capabilities": {
                "supports_image_to_video": True,
                "supports_audio_generation": True,
                "multi_shot_consistency": True,
            },
            "pricing_notes": "Estimado entre $0.08 e $0.14/s em 720p (maior quando inclui áudio nativo).",
            "documentation_url": "https://app.klingai.com/global/dev",
        },
        {
            "slug": "luma",
            "name": "Luma AI (Ray)",
            "category": "video",
            "status": "planned",
            "is_enabled": False,
            "base_url": "https://api.lumalabs.ai",
            "capabilities": {
                "supports_image_to_video": True,
                "camera_motion_control": True,
                "resolutions": ["720p", "1080p"],
            },
            "pricing_notes": "Estimado em ~$0.06/s em 720p; multiplicadores para 1080p e HDR.",
            "documentation_url": "https://docs.lumalabs.ai/",
        },
        {
            "slug": "fal-ai",
            "name": "fal.ai (Agregador Serverless)",
            "category": "video",
            "status": "planned",
            "is_enabled": False,
            "base_url": "https://queue.fal.run",
            "capabilities": {
                "aggregator": True,
                "models_hosted": ["Kling", "MiniMax Hailuo", "Wan"],
                "async_queue": True,
            },
            "pricing_notes": "Pré-pago por segundo/execução (ex.: MiniMax Hailuo ~$0.04-$0.05/s em 720p).",
            "documentation_url": "https://docs.fal.ai/",
        },
    ]

    for item in catalog:
        existing = db.query(Provider).filter(Provider.slug == item["slug"]).first()
        if existing is None:
            db.add(Provider(**item))
        else:
            # Atualiza apenas status dinâmico do gateway LLM e documentação
            if item["slug"] == "openrouter-llm":
                existing.status = openrouter_llm_status
                existing.is_enabled = openrouter_llm_enabled
                existing.base_url = item["base_url"]
                existing.capabilities = item["capabilities"]

    db.commit()
