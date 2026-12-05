"""Exceções de domínio e HTTP mapeadas com mensagens claras em português."""

from __future__ import annotations

from typing import Any


class IraFlowError(Exception):
    """Exceção base da aplicação IRA FLOW."""

    status_code: int = 400
    code: str = "IRA_FLOW_ERROR"

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        status_code: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code
        if status_code is not None:
            self.status_code = status_code
        self.details = details or {}


class NotFoundError(IraFlowError):
    """Recurso solicitado não encontrado."""

    status_code = 404
    code = "NOT_FOUND"


class ConfigurationError(IraFlowError):
    """Configuração obrigatória ausente ou inválida (ex.: OPENROUTER_API_KEY)."""

    status_code = 503
    code = "CONFIGURATION_ERROR"


class ProviderError(IraFlowError):
    """Erro retornado por provedor externo de IA ou geração audiovisual."""

    status_code = 502
    code = "PROVIDER_ERROR"


class ValidationDomainError(IraFlowError):
    """Violação de regra de negócio ou integridade de fluxo."""

    status_code = 422
    code = "VALIDATION_ERROR"
