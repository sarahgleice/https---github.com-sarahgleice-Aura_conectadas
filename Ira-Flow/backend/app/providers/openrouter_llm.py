"""Implementação real e resiliente de cliente LLM via OpenRouter (/chat/completions e /models)."""

from __future__ import annotations

import asyncio
import json
import logging
import random
import re
import time
from typing import Any, TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from app.core.config import Settings
from app.core.exceptions import ConfigurationError, ProviderError
from app.providers.llm_base import LLMProvider, ModelConfig

logger = logging.getLogger("ira_flow.openrouter_llm")

T = TypeVar("T", bound=BaseModel)

RETRYABLE_STATUS_CODES = {429, 502, 503, 504}


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    """Extrai e valida JSON mesmo quando o modelo envolve a resposta em code fences."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, re.IGNORECASE)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end > start:
            try:
                parsed = json.loads(cleaned[start : end + 1])
            except json.JSONDecodeError:
                raise ProviderError(
                    "O modelo retornou uma resposta fora do formato JSON esperado.",
                    code="OPENROUTER_INVALID_JSON",
                    details={"raw_excerpt": cleaned[:400]},
                ) from exc
        else:
            raise ProviderError(
                "O modelo retornou uma resposta sem JSON estruturado válido.",
                code="OPENROUTER_INVALID_JSON",
                details={"raw_excerpt": cleaned[:400]},
            ) from exc

    if not isinstance(parsed, dict):
        raise ProviderError(
            "A resposta JSON do modelo deve ser um objeto na raiz.",
            code="OPENROUTER_INVALID_JSON",
        )
    return parsed


def _parse_openrouter_error(response: httpx.Response) -> tuple[str, str | None, dict[str, Any]]:
    """Extrai o envelope oficial de erro do OpenRouter (`error.message`, `metadata.limit_source`)."""
    try:
        body = response.json()
    except ValueError:
        return response.text[:400], None, {}

    if not isinstance(body, dict):
        return str(body)[:400], None, {}

    err = body.get("error")
    if isinstance(err, dict):
        message = str(err.get("message") or response.text[:400])
        metadata = err.get("metadata") if isinstance(err.get("metadata"), dict) else {}
        limit_source = metadata.get("limit_source")
        return message, str(limit_source) if limit_source else None, metadata

    return response.text[:400], None, {}


class OpenRouterLLMProvider(LLMProvider):
    """Cliente assíncrono oficial para OpenRouter Chat Completions e Models API."""

    provider_slug = "openrouter-llm"

    def __init__(
        self,
        settings: Settings,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.settings = settings
        self._transport = transport

    def _ensure_configured(self) -> str:
        if not self.settings.OPENROUTER_API_KEY:
            raise ConfigurationError(
                "OPENROUTER_API_KEY não está configurada. Defina a chave no arquivo `.env` na raiz de `Ira-Flow/` para executar análise de roteiros com IA.",
                code="OPENROUTER_NOT_CONFIGURED",
            )
        return self.settings.OPENROUTER_API_KEY

    def _build_headers(self, api_key: str) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:3000",
            "X-OpenRouter-Title": "IRA FLOW Studio",
        }

    def _compute_backoff(self, attempt: int, retry_after_header: str | None) -> float:
        if retry_after_header:
            try:
                parsed = float(retry_after_header)
                if parsed >= 0:
                    return min(parsed, 15.0)
            except ValueError:
                pass
        base = self.settings.OPENROUTER_RETRY_BASE_DELAY
        if base <= 0:
            return 0.0
        jitter = random.uniform(0.0, 0.35)
        return min((base * (2**attempt)) + jitter, 20.0)

    def _raise_for_status(self, response: httpx.Response) -> None:
        msg, limit_source, metadata = _parse_openrouter_error(response)
        status_code = response.status_code

        if status_code == 401:
            raise ProviderError(
                "OPENROUTER_API_KEY inválida ou expirada (HTTP 401). Verifique suas credenciais.",
                status_code=401,
                code="OPENROUTER_UNAUTHORIZED",
            )
        if status_code == 402:
            raise ProviderError(
                f"Créditos insuficientes na conta OpenRouter (HTTP 402): {msg}",
                status_code=402,
                code="OPENROUTER_INSUFFICIENT_CREDITS",
            )
        if status_code == 403:
            raise ProviderError(
                f"Limite de orçamento ou política da chave atingido no OpenRouter (HTTP 403): {msg}",
                status_code=403,
                code="OPENROUTER_BUDGET_LIMIT",
            )
        if status_code == 429:
            source_hint = f" (origem: {limit_source})" if limit_source else ""
            raise ProviderError(
                f"Limite de requisições atingido no OpenRouter{source_hint} (HTTP 429). {msg}",
                status_code=429,
                code="OPENROUTER_RATE_LIMIT",
                details={"limit_source": limit_source, **metadata},
            )
        if status_code in (400, 422):
            raise ProviderError(
                f"Parâmetros rejeitados pelo OpenRouter (HTTP {status_code}): {msg}",
                status_code=422,
                code="OPENROUTER_INVALID_REQUEST",
                details=metadata,
            )
        if status_code in (502, 503, 504):
            raise ProviderError(
                f"Provedor upstream temporariamente indisponível no OpenRouter (HTTP {status_code}): {msg}",
                status_code=502,
                code="OPENROUTER_UPSTREAM_ERROR",
            )
        raise ProviderError(
            f"OpenRouter retornou erro HTTP {status_code}: {msg}",
            status_code=502,
            code="OPENROUTER_HTTP_ERROR",
        )

    async def generate_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[T],
        model_config: ModelConfig,
    ) -> tuple[T, dict[str, Any]]:
        api_key = self._ensure_configured()
        endpoint = f"{self.settings.OPENROUTER_BASE_URL}/chat/completions"

        schema_json = json.dumps(response_schema.model_json_schema(), ensure_ascii=False)
        enriched_system = (
            f"{system_prompt}\n\n"
            "RESPONDA EXCLUSIVAMENTE COM UM OBJETO JSON VÁLIDO compatível com o seguinte JSON Schema:\n"
            f"{schema_json}"
        )

        use_response_format = True
        max_retries = self.settings.OPENROUTER_MAX_RETRIES
        timeout = httpx.Timeout(self.settings.OPENROUTER_TIMEOUT_SECONDS, connect=15.0)
        client_kwargs: dict[str, Any] = {"timeout": timeout}
        if self._transport is not None:
            client_kwargs["transport"] = self._transport

        headers = self._build_headers(api_key)
        started_at = time.perf_counter()
        last_exc: Exception | None = None
        response: httpx.Response | None = None
        attempts_made = 0

        for attempt in range(max_retries + 1):
            attempts_made = attempt + 1
            payload: dict[str, Any] = {
                "model": model_config.model,
                "temperature": model_config.temperature,
                "max_tokens": model_config.max_tokens,
                "messages": [
                    {"role": "system", "content": enriched_system},
                    {"role": "user", "content": user_prompt},
                ],
            }
            if use_response_format:
                payload["response_format"] = {"type": "json_object"}

            try:
                async with httpx.AsyncClient(**client_kwargs) as client:
                    response = await client.post(endpoint, headers=headers, json=payload)
            except httpx.TimeoutException as exc:
                last_exc = exc
                logger.warning(
                    "OpenRouter timeout | role=%s model=%s attempt=%s/%s",
                    model_config.role,
                    model_config.model,
                    attempts_made,
                    max_retries + 1,
                )
                if attempt < max_retries:
                    await asyncio.sleep(self._compute_backoff(attempt, None))
                    continue
                raise ProviderError(
                    "Tempo limite excedido ao aguardar resposta do OpenRouter após tentativas.",
                    status_code=504,
                    code="OPENROUTER_TIMEOUT",
                ) from exc
            except httpx.HTTPError as exc:
                last_exc = exc
                logger.warning(
                    "OpenRouter connection error | role=%s model=%s attempt=%s/%s err=%s",
                    model_config.role,
                    model_config.model,
                    attempts_made,
                    max_retries + 1,
                    type(exc).__name__,
                )
                if attempt < max_retries:
                    await asyncio.sleep(self._compute_backoff(attempt, None))
                    continue
                raise ProviderError(
                    f"Falha de conexão com o OpenRouter: {exc}",
                    status_code=502,
                    code="OPENROUTER_CONNECTION_ERROR",
                ) from exc

            # Fallback caso algum provedor upstream no OpenRouter não aceite response_format
            if response.status_code in (400, 422) and use_response_format:
                err_msg, _, _ = _parse_openrouter_error(response)
                if "response_format" in err_msg.lower() or "json_object" in err_msg.lower():
                    logger.info(
                        "OpenRouter fallback sem response_format | role=%s model=%s",
                        model_config.role,
                        model_config.model,
                    )
                    use_response_format = False
                    continue

            if response.status_code in RETRYABLE_STATUS_CODES and attempt < max_retries:
                delay = self._compute_backoff(attempt, response.headers.get("Retry-After"))
                logger.warning(
                    "OpenRouter retryable HTTP %s | role=%s model=%s attempt=%s/%s wait=%.2fs",
                    response.status_code,
                    model_config.role,
                    model_config.model,
                    attempts_made,
                    max_retries + 1,
                    delay,
                )
                await asyncio.sleep(delay)
                continue

            if response.status_code >= 400:
                self._raise_for_status(response)

            break

        if response is None:
            raise ProviderError(
                f"Falha ao obter resposta do OpenRouter: {last_exc}",
                code="OPENROUTER_CONNECTION_ERROR",
            )

        body = response.json()
        # OpenRouter pode reportar erro em payload mesmo em casos excepcionais
        if isinstance(body, dict) and isinstance(body.get("error"), dict):
            err = body["error"]
            raise ProviderError(
                f"Erro retornado pelo OpenRouter: {err.get('message', 'Erro desconhecido')}",
                code="OPENROUTER_UPSTREAM_ERROR",
            )

        choices = body.get("choices") or []
        if not choices:
            raise ProviderError(
                "OpenRouter não retornou choices na resposta.",
                code="OPENROUTER_EMPTY_RESPONSE",
            )

        content = choices[0].get("message", {}).get("content")
        if not content or not isinstance(content, str):
            raise ProviderError(
                "OpenRouter retornou conteúdo vazio na mensagem do modelo.",
                code="OPENROUTER_EMPTY_CONTENT",
            )

        parsed_json = _extract_json_object(content)
        try:
            validated = response_schema.model_validate(parsed_json)
        except ValidationError as exc:
            raise ProviderError(
                f"Resposta do modelo não atendeu ao contrato estruturado esperado: {exc.errors()[0]['msg']}",
                code="OPENROUTER_SCHEMA_MISMATCH",
                details={"validation_errors": exc.errors()[:5]},
            ) from exc

        latency_ms = round((time.perf_counter() - started_at) * 1000, 1)
        usage = body.get("usage", {}) if isinstance(body.get("usage"), dict) else {}
        resolved_model = body.get("model", model_config.model)

        logger.info(
            "OpenRouter OK | role=%s model=%s attempts=%s latency_ms=%.1f total_tokens=%s",
            model_config.role,
            resolved_model,
            attempts_made,
            latency_ms,
            usage.get("total_tokens"),
        )

        metadata = {
            "provider": self.provider_slug,
            "model": resolved_model,
            "usage": usage,
            "attempts": attempts_made,
            "latency_ms": latency_ms,
        }
        return validated, metadata

    async def list_available_models(self, limit: int = 40) -> list[dict[str, Any]]:
        """Consulta catálogo real de modelos em GET /api/v1/models (somente se configurado)."""
        if not self.settings.OPENROUTER_API_KEY:
            return []

        endpoint = f"{self.settings.OPENROUTER_BASE_URL}/models"
        headers = self._build_headers(self.settings.OPENROUTER_API_KEY)
        client_kwargs: dict[str, Any] = {"timeout": httpx.Timeout(20.0, connect=10.0)}
        if self._transport is not None:
            client_kwargs["transport"] = self._transport

        try:
            async with httpx.AsyncClient(**client_kwargs) as client:
                response = await client.get(endpoint, headers=headers)
        except httpx.HTTPError as exc:
            logger.warning("Falha ao consultar modelos OpenRouter: %s", type(exc).__name__)
            return []

        if response.status_code >= 400:
            return []

        body = response.json()
        raw_models = body.get("data", []) if isinstance(body, dict) else []
        catalog: list[dict[str, Any]] = []
        for item in raw_models[:limit]:
            if not isinstance(item, dict) or not item.get("id"):
                continue
            catalog.append(
                {
                    "id": item["id"],
                    "name": item.get("name", item["id"]),
                    "context_length": item.get("context_length"),
                    "supported_parameters": item.get("supported_parameters", []),
                }
            )
        return catalog
