# Arquitetura de Agentes e Skills — IRA FLOW

## 1. Sistema de Skills (`.agents/skills/`)

As Skills são documentos técnicos versionados em Markdown com frontmatter YAML, carregados dinamicamente pelo `SkillLoader` (`backend/app/agents/base.py`):

1. **`cinematic-realism`**: Regras permanentes de fotografia 35mm, iluminação motivada, texturas micro-realistas, anatomia humana, física de câmera e guardrails negativos contra estética sintética (extraídos dinamicamente pelo `SkillLoader.extract_negative_constraints()`).
2. **`visual-continuity`**: Define a **Character Bible**, a **Environment Bible** e o princípio da **Fonte de Verdade Visual** para impedir mutações não autorizadas entre cenas.
3. **`cinematic-direction`**: Padroniza plano (`shot_type`), lente, ângulo, movimento de câmera, blocking, ações, iluminação, atmosfera, duração (4–8s recomendados) e transições.

---

## 2. Os 7 Agentes do Estúdio (MVP 0.2)

| Ordem | Agente | Status MVP 0.2 | Responsabilidade |
| :--- | :--- | :--- | :--- |
| 01 | **Script Analyst** | Ativo (OpenRouter LLM) | Interpreta roteiro integral, conflitos, objetos importantes, mudanças temporais/espaciais e separa fatos explícitos de inferências. |
| 02 | **Creative Director** | Ativo (OpenRouter LLM) | Interpreta intenção narrativa e define proposta estética, linguagem visual, tom e unidade estética (respeitando estética já aprovada). |
| 03 | **Scene Architect** | Ativo (OpenRouter LLM) | Divide roteiro em cenas com início/fim, ações ordenadas, locais, trechos originais e duração estimada. |
| 04 | **Visual Supervisor** | Ativo | Audita Character/Environment Bible, detecta inconsistências e separa `confirmed_traits` de `undefined_traits`. |
| 05 | **Cinematographer** | Ativo (OpenRouter LLM) | Define plano, enquadramento, ângulo, lente, DoF, iluminação, temperatura de cor, movimento, composição e atmosfera; suporta reinterpretação por cena. |
| 06 | **Prompt Engineer** | Ativo | Compila especificações em formato universal estruturado de 10 blocos (agnóstico a provedor) + preview separado de provedor. |
| 07 | **Production Manager** | Baseline (Preparação) | Valida aprovação da cena e cria `GenerationJob` na fila sem simular geração de vídeo. |

---

## 3. Seleção de Modelos, Resiliência OpenRouter e Tratamento de Erros

- **`ModelConfigRegistry`** (`backend/app/providers/llm_base.py`) centraliza modelos por papel via `OPENROUTER_DEFAULT_MODEL` e overrides opcionais por agente no `.env`, aceitando `model_override` por requisição.
- **Resiliência oficial OpenRouter** (`backend/app/providers/openrouter_llm.py`):
  - Timeout configurável (`OPENROUTER_TIMEOUT_SECONDS`) e retries exponenciais (`OPENROUTER_MAX_RETRIES`) com suporte a `Retry-After` para HTTP `429`/`502`/`503`/`504` e falhas de rede.
  - Fallback automático sem `response_format` se um modelo upstream não suportar `json_object`.
  - Mapeamento explícito do envelope de erro oficial (`401`, `402`, `403`, `429` com `limit_source`, `400/422`) e logs sem exposição da chave API.
  - Descoberta de modelos reais em `GET /api/v1/models` (exposto em `GET /api/v1/models`).
