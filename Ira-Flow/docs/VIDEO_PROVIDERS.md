# Pesquisa Técnica de Provedores de Geração de Vídeo — IRA FLOW

Este documento consolida a investigação realizada antes da implementação de integrações reais de vídeo, garantindo que o **IRA FLOW** não presuma compatibilidade nem simule gerações inexistentes.

---

## 1. OpenRouter Video Generation API (Avaliação Primária)

O OpenRouter disponibiliza uma **Video Generation API assíncrona** dedicada (distinta do endpoint de chat `/chat/completions`):

- **Descoberta obrigatória de modelos**: `GET /api/v1/videos/models` (ou `GET /api/v1/models?output_modalities=video`). Nem todo modelo do OpenRouter suporta saída de vídeo; consultar previamente `supported_durations`, `supported_resolutions`, `supported_aspect_ratios`, `supported_frame_images` (`first_frame` / `last_frame`) e `generate_audio`.
- **Ciclo assíncrono Submit → Poll → Download**:
  1. `POST /api/v1/videos` → retorna `202 Accepted` com `id` e `polling_url` (suporta `callback_url` webhook).
  2. `GET /api/v1/videos/{jobId}` → polling recomendado a cada 10–30 segundos até `completed`, `failed`, `cancelled` ou `expired`.
  3. `GET /api/v1/videos/{jobId}/content` → stream binário `video/mp4`.
- **Autenticação**: `Authorization: Bearer <OPENROUTER_API_KEY>` (mesma chave base, com cobrança por segundo de vídeo gerado conforme modelo upstream: Google Veo, Wan, ByteDance Seedance).
- **Situação no MVP 0.1**: O contrato e o construtor de payload estão implementados em `backend/app/providers/openrouter_video.py`; o disparo pago permanece bloqueado até validação explícita com créditos e testes de fumaça.

---

## 2. Comparativo de Provedores Especializados e Agregadores

| Provedor / Agregador | Modelo / Linha | Custo Estimado (720p) | Pontos Fortes | Limitações / Observações |
| :--- | :--- | :--- | :--- | :--- |
| **OpenRouter Video API** | Veo 3.1, Wan, Seedance | Variável por segundo/SKU | Chave única já usada nos LLMs; API padronizada com descoberta de parâmetros. | Disponibilidade e limites rígidos variam por modelo upstream (`400` se duração inválida). |
| **Runway Dev API** | Gen-4 Turbo / Gen-4.5 | ~$0.05/s (5 créd/s) a ~$0.12/s (12 créd/s) | Alta qualidade cinematográfica; suporte a image-to-video. | Sistema próprio de créditos e limites de duração (5s/10s). |
| **Kling AI** | Standard / Pro | ~$0.08 – $0.14/s | Boa consistência multi-shot e opção de áudio nativo. | Áudio e 1080p elevam o custo em ~1.5x–2x. |
| **Luma AI** | Ray | ~$0.06/s | Controle de movimento de câmera e fidelidade visual. | Multiplicadores para 1080p/HDR. |
| **fal.ai / Replicate** | Kling, MiniMax Hailuo, Wan | ~$0.04 – $0.05/s (Hailuo) | Agregação serverless pré-paga para testar múltiplos pesos abertos e proprietários. | Esquemas de entrada diferem por modelo hospedado; exige adaptador por endpoint. |

---

## 3. Critérios para Ativação Pós-MVP 0.1

1. Validação de saldo/créditos e rate limits na conta do provedor escolhido.
2. Adição das variáveis específicas no `.env.example` (somente para o provedor ativado).
3. Implementação de worker assíncrono com polling resiliente, retry com backoff e download para `storage/generated/<projeto>/`.
4. Registro de `GeneratedAsset` apenas após verificação do arquivo MP4 salvo em disco.
