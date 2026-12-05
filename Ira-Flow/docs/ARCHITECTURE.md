# Arquitetura do Sistema — IRA FLOW

## 1. Visão Geral

O **IRA FLOW** foi projetado com arquitetura modular, desenvolvimento local-first e fronteiras explícitas entre interface de direção, API de orquestração, agentes de IA, provedores externos e camada de armazenamento.

```mermaid
flowchart LR
    UI["Frontend Next.js + React + TS"] -->|"REST JSON /api/v1"| API["Backend FastAPI"]
    API --> SVC["Camada de Serviços"]
    SVC --> DB[("SQLite / PostgreSQL via SQLAlchemy + Alembic")]
    SVC --> FS[("LocalStorageService /storage")]
    SVC --> ORCH["ProductionPipelineOrchestrator"]
    ORCH --> SKILLS[".agents/skills/*/SKILL.md"]
    ORCH --> LLM["OpenRouterLLMProvider"]
    SVC --> VID["VideoProvider Interface (Contrato)"]
    LLM -->|"HTTPS /chat/completions"| OR["OpenRouter API"]
```

---

## 2. Separação de Responsabilidades

1. **Frontend (`frontend/`)**:
   - Next.js App Router com TypeScript estrito e Tailwind CSS v4.
   - `src/services/api.ts` concentra toda comunicação HTTP com tratamento tipado de erros (`OPENROUTER_NOT_CONFIGURED`, `BACKEND_UNREACHABLE`).
   - `src/features/*` organiza cada domínio funcional de forma independente.

2. **Backend (`backend/app/`)**:
   - **`core/`**: `Settings` (Pydantic Settings com validação de `.env`), exceções de domínio mapeadas para códigos HTTP claros, logging e `LocalStorageService` preparado para troca por object storage (S3/GCS).
   - **`database/` & `models/`**: SQLAlchemy 2.0 com UUIDs em string, timestamps UTC, integridade referencial ativada (`PRAGMA foreign_keys=ON` no SQLite) e migrações gerenciadas por Alembic.
   - **`providers/`**: Abstrações desacopladas (`LLMProvider`, `VideoProvider`) e `ModelConfigRegistry` para selecionar modelos por papel sem acoplar os agentes ao SDK de um fornecedor específico.
   - **`agents/`**: Arquitetura própria extensível de 7 agentes cinematográficos alimentada dinamicamente pelos arquivos `SKILL.md`.
   - **`services/`**: Regras de negócio, auditoria em `RevisionHistory`, sincronização segura das Bibles (sem sobrescrever registros aprovados) e preparação de jobs.

---

## 3. Decisões Arquiteturais Importantes

- **Sem OpenBot no MVP 0.1**: A orquestração usa um pipeline próprio e tipado (`ProductionPipelineOrchestrator`), mantendo interfaces simples para futura integração externa se necessário.
- **Proteção da Fonte de Verdade**: `PlanningService` nunca sobrescreve personagens ou ambientes marcados com `is_approved = true`.
- **Segurança de Credenciais**: Chaves vivem exclusivamente em `.env` (não versionado) e nunca são expostas no frontend ou em logs.
- **Preparação para Nuvem e Escala**:
  - Banco: troca transparente de SQLite para PostgreSQL via `DATABASE_URL` e Alembic.
  - Storage: `StorageBackend` Protocol abstrai leitura/escrita por slug de projeto.
  - Geração assíncrona: `GenerationJob` já modela `attempt_number`, `external_job_id`, `request_payload`, `response_metadata` e `error_message` para futuros workers (Celery/ARQ/Redis).
