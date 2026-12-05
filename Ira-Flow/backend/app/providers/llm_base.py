"""Abstração desacoplada para provedores LLM e registro independente de modelos."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


@dataclass(frozen=True)
class ModelConfig:
    """Configuração de modelo por papel de agente."""

    role: str
    model: str
    temperature: float = 0.2
    max_tokens: int = 4096


class ModelConfigRegistry:
    """Camada independente para seleção e configuração dos modelos por agente."""

    def __init__(
        self,
        default_model: str,
        role_models: dict[str, str | None] | None = None,
    ) -> None:
        self.default_model = default_model.strip()
        overrides = role_models or {}

        def _pick(role: str) -> str:
            custom = overrides.get(role)
            return custom.strip() if custom and custom.strip() else self.default_model

        self._configs: dict[str, ModelConfig] = {
            "script_analyst": ModelConfig(
                role="script_analyst",
                model=_pick("script_analyst"),
                temperature=0.15,
                max_tokens=4096,
            ),
            "creative_director": ModelConfig(
                role="creative_director",
                model=_pick("creative_director"),
                temperature=0.3,
                max_tokens=3072,
            ),
            "scene_architect": ModelConfig(
                role="scene_architect",
                model=_pick("scene_architect"),
                temperature=0.2,
                max_tokens=6144,
            ),
            "cinematographer": ModelConfig(
                role="cinematographer",
                model=_pick("cinematographer"),
                temperature=0.2,
                max_tokens=6144,
            ),
            "prompt_engineer": ModelConfig(
                role="prompt_engineer",
                model=_pick("prompt_engineer"),
                temperature=0.1,
                max_tokens=4096,
            ),
        }

    def get_for_role(self, role: str, model_override: str | None = None) -> ModelConfig:
        base = self._configs.get(
            role,
            ModelConfig(role=role, model=self.default_model),
        )
        if model_override and model_override.strip():
            return ModelConfig(
                role=base.role,
                model=model_override.strip(),
                temperature=base.temperature,
                max_tokens=base.max_tokens,
            )
        return base

    def as_dict(self) -> dict[str, dict[str, Any]]:
        return {
            role: {
                "model": cfg.model,
                "temperature": cfg.temperature,
                "max_tokens": cfg.max_tokens,
            }
            for role, cfg in self._configs.items()
        }


class LLMProvider(ABC):
    """Contrato abstrato para provedores de modelos de linguagem."""

    provider_slug: str

    @abstractmethod
    async def generate_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[T],
        model_config: ModelConfig,
    ) -> tuple[T, dict[str, Any]]:
        """Executa inferência e devolve objeto Pydantic validado + metadados de uso."""

    @abstractmethod
    async def list_available_models(self, limit: int = 40) -> list[dict[str, Any]]:
        """Lista modelos disponíveis no provedor quando configurado."""
