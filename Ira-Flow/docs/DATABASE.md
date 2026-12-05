# Banco de Dados — IRA FLOW

## 1. Estratégia de Persistência

- **Motor inicial**: SQLite local (`storage/ira_flow.db`) com `PRAGMA foreign_keys=ON`.
- **Migrações**: Gerenciadas por **Alembic** (`0001_initial_schema.py` e `0002_mvp02_cinematic_intelligence.py`).
- **Portabilidade PostgreSQL**: Todos os identificadores primários usam UUID4 em `String(36)` e colunas estruturadas usam `JSON` padrão SQLAlchemy, evitando tipos proprietários do SQLite.
- **Auditoria e Versionamento**: `Project`, `Script`, `Character`, `Environment`, `Scene` e `ProjectMemory` mantêm campo `version` incremental e registram eventos em `RevisionHistory`.

---

## 2. Diagrama Entidade-Relacionamento

```mermaid
erDiagram
    Project ||--|| ProjectMemory : "possui"
    Project ||--o{ Script : "contém"
    Project ||--o{ Character : "mantém"
    Project ||--o{ Environment : "mantém"
    Project ||--o{ VisualReference : "armazena"
    Project ||--o{ Scene : "organiza"
    Project ||--o{ GenerationJob : "enfileira"
    Project ||--o{ GeneratedAsset : "guarda"
    Project ||--o{ RevisionHistory : "audita"

    Script ||--o{ Scene : "origina"
    Character ||--o{ VisualReference : "referenciado_por"
    Environment ||--o{ VisualReference : "referenciado_por"

    Scene }o--o{ Character : "scene_characters"
    Scene }o--o{ Environment : "scene_environments"
    Scene }o--o{ VisualReference : "scene_references"

    Scene ||--o{ GenerationJob : "tentativas"
    Provider ||--o{ GenerationJob : "executa"
    GenerationJob ||--o{ GeneratedAsset : "produz"
    Scene ||--o{ GeneratedAsset : "recebe"
```

---

## 3. Entidades Implementadas

1. `projects` (`Project`): metadados do projeto, slug único, estilo visual, aspect ratio, status e versão.
2. `project_memories` (`ProjectMemory`): Memória Visual v1 isolada por projeto — direção criativa, tom cinematográfico, paleta cromática, bíblia de iluminação, linguagem de câmera, referências descritivas, objetos recorrentes, identidades/perfis, decisões anteriores e trava `aesthetic_approved`.
3. `revision_histories` (`RevisionHistory`): trilha de auditoria de criações, edições, análises, reinterpretações, aprovações e preparação de jobs.
4. `analysis_runs` (`AnalysisRun`): rastreamento em tempo real das 6 etapas do pipeline de agentes (`status`, `current_stage`, `current_agent`, `progress_percent`, `stages`, `total_tokens`, `error_code`).
4. `scripts` (`Script`): roteiros versionados, idioma, status (`draft`, `analyzing`, `analyzed`, `failed`), resumo analítico e `last_error` para reprocessamento.
5. `characters` (`Character`): Character Bible (idade aparente, físico, cabelo, vestuário, acessórios, regras de continuidade, `is_approved`).
6. `environments` (`Environment`): Environment Bible (tipo INT/EXT, descrição, arquitetura, props, iluminação, horário, atmosfera, `is_approved`).
7. `visual_references` (`VisualReference`): referências visuais aprovadas como `is_source_of_truth`.
8. `scenes` (`Scene`): decupagem técnica completa (plano, lente, ângulo, movimento, blocking, ação principal/secundária, iluminação, atmosfera, duração, transições, `continuity_status`, `continuity_warnings`, `applied_skills`, `compiled_prompt`, `negative_prompt`, `provider_payload_preview`, `approval_status`).
9. `providers` (`Provider`): catálogo de provedores LLM e de geração de vídeo.
10. `generation_jobs` (`GenerationJob`) e `generated_assets` (`GeneratedAsset`): fila de preparação/execução por cena (`attempt_number`) e registro de arquivos reais gerados.
