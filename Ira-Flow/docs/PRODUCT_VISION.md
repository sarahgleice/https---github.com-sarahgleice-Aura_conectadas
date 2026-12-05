# Visão de Produto — IRA FLOW

## Missão

Transformar o **IRA FLOW** de um planejador cinematográfico assistido por IA (MVP 0.1) em uma **linha de produção audiovisual completa, escalável e auditável**, onde diretores e criadores mantêm controle absoluto sobre narrativa, estética, continuidade e custos.

---

## Roadmap Evolutivo

### Fase 1 — MVP 0.1 (Atual: Fundação e Planejamento)
- Gestão multi-projeto com memória visual (`ProjectMemory`) e histórico de revisões.
- Versionamento de roteiros e análise estruturada via OpenRouter.
- Character Bible e Environment Bible com aprovação como fonte de verdade.
- Decupagem técnica de cenas, aplicação das 3 Skills permanentes, compilação de prompts e revisão/aprovação em Storyboard.
- Preparação de payloads de geração sem simulação enganosa.

### Fase 2 — Geração Audiovisual Real & Referências Visuais
- Upload e geração de frames-chave (Keyframes) na `VisualReference` para *image-to-video* consistente.
- Ativação do `OpenRouterVideoProvider` e adaptadores Runway/fal.ai com fila assíncrona, polling automático e reprocessamento seletivo por cena.

### Fase 3 — Montagem, Áudio e Pós-Produção (FFmpeg)
- Integração com **FFmpeg** para concatenação de clipes aprovados, aplicação de transições (`cut`, `dissolve`, `fade`), mixagem de trilha/diálogos e exportação em `storage/exports/`.

### Fase 4 — Escala e Nuvem
- Migração para **PostgreSQL**, workers distribuídos e object storage (S3/GCS) mantendo a mesma arquitetura modular construída na fundação.
