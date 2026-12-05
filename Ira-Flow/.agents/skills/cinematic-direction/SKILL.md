---
name: cinematic-direction
version: 1.0.0
description: Especificação técnica de direção de cena: enquadramento, lente, ângulo, movimento de câmera, marcação, iluminação, duração e transições.
---

# Skill 03 — Cinematic Direction

Esta Skill define a gramática técnica que transforma beats narrativos de um roteiro em planos cinematográficos executáveis por modelos de geração de vídeo e revisáveis em storyboard.

## 1. Parâmetros Obrigatórios por Cena
Toda cena planejada no **IRA FLOW** deve especificar de forma explícita e estruturada:

1. **Plano e Enquadramento (`shot_type`)**:
   - `EWS` (Extreme Wide Shot), `WS` (Wide Shot), `MWS` (Medium Wide Shot), `MS` (Medium Shot), `MCU` (Medium Close-Up), `CU` (Close-Up), `ECU` (Extreme Close-Up), `OTS` (Over-the-Shoulder), `POV` (Point of View), `INSERT` (Plano Detalhe).
2. **Tipo de Lente (`lens`)**:
   - Distância focal e caráter óptico (ex.: `24mm wide spherical`, `35mm cinema prime`, `50mm standard prime`, `85mm portrait prime`, `40mm anamorphic`).
3. **Ângulo de Câmera (`camera_angle`)**:
   - `eye-level`, `low-angle`, `high-angle`, `dutch-angle` (usar com parcimônia dramática), `bird-eye`, `ground-level`.
4. **Movimento de Câmera (`camera_movement`)**:
   - `static`, `slow push-in`, `slow pull-out`, `tracking left/right`, `dolly forward`, `handheld subtle`, `pan`, `tilt`, `crane up/down`, `steadicam follow`.
5. **Posição dos Personagens (`character_blocking`)**:
   - Localização em quadro (esquerda/centro/direita, primeiro plano/fundo), orientação corporal e distância relativa entre personagens.
6. **Ação Principal (`main_action`)**:
   - Único evento dramático claro e realizável dentro da duração do clipe (evitar empilhar múltiplas ações complexas em um único plano curto).
7. **Ações Secundárias (`secondary_actions`)**:
   - Movimentos sutis de ambiente ou figurantes que dão vida ao quadro (folhas ao vento, vapor, reflexo de tráfego distante, respiração).
8. **Iluminação (`lighting`)**:
   - Direção, qualidade (dura/difusa), fontes motivadas e contraste da cena.
9. **Atmosfera (`atmosphere`)**:
   - Clima emocional e físico (neblina leve, poeira em suspensão no feixe de luz, tensão silenciosa, chuva fina).
10. **Duração (`duration_seconds`)**:
    - Compatível com provedores de geração de vídeo modernos: padrão recomendado entre **4 e 8 segundos** (mínimo 2s, máximo 15s por segmento atômico).
11. **Transições (`transition_in` / `transition_out`)**:
    - `cut`, `hard-cut`, `match-cut`, `dissolve`, `fade-in`, `fade-out`, `L-cut`, `J-cut`.
12. **Continuidade com Cenas Anteriores (`continuity_notes`)**:
    - Gancho visual e temporal herdado do plano anterior (posição de saída, direção de movimento, iluminação remanescente).

## 2. Boas Práticas de Decupagem
- Abrir sequências com plano de estabelecimento (`WS` ou `MWS`) antes de fechar em `MCU`/`CU`, salvo quando a intenção dramática exigir entrada subjetiva.
- Garantir que cada plano tenha **uma intenção narrativa clara** e descreva o que a câmera efetivamente **vê e ouve**, evitando abstrações literárias impossíveis de fotografar.
- Adaptar o ritmo da duração ao peso dramático: planos contemplativos ou de revelação entre `6s–8s`; planos de ação ou reação rápida entre `4s–5s`.
