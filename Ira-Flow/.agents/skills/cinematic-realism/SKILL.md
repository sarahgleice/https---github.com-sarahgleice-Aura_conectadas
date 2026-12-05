---
name: cinematic-realism
version: 1.0.0
description: Diretrizes permanentes de realismo fotográfico, física de câmera, anatomia humana e coerência cromática para produção cinematográfica com IA.
---

# Skill 01 — Cinematic Realism

Esta Skill define os padrões técnicos obrigatórios de realismo audiovisual aplicados a todas as cenas planejadas no **IRA FLOW**. Seu objetivo é garantir estética cinematográfica verossímil e eliminar artefatos sintéticos.

## 1. Realismo Fotográfico e Óptico
- Emular comportamento óptico de cinema em 35mm ou sensor full-frame digital (ARRI Alexa / RED V-Raptor), com microcontraste orgânico, resposta suave de altas luzes (highlight roll-off) e grão fílmico sutil e uniforme.
- Respeitar leis ópticas da lente escolhida: distorção geométrica coerente com grande-angular (24mm–28mm), compressão espacial natural em teleobjetivas (85mm–135mm) e queda progressiva de foco (bokeh físico, nunca desfoque gaussiano artificial).
- Evitar estética de render 3D polido, iluminação de catálogo publicitário sem motivação ou nitidez digital excessiva (over-sharpening).

## 2. Iluminação Natural e Motivada
- Toda fonte de luz em cena deve possuir motivação espacial explícita (luz solar direta ou filtrada, janela, luminária prática, néon urbano, fogo, tela, poste).
- Especificar relação entre luz principal (key light), preenchimento (fill light) e recorte (rim/backlight) mantendo razão de contraste compatível com a narrativa.
- Manter coerência de temperatura de cor (ex.: tungstênio 3200K em interiores práticos vs. luz do dia 5600K ou crepúsculo frio).
- Preservar sombras com densidade realista e oclusão de contato no solo e objetos.

## 3. Texturas Micro-Realistas
- Pele humana com poros visíveis, variações naturais de tom, oleosidade sutil, pelos finos e marcas de expressão condizentes com a idade.
- Tecidos com trama, dobras, peso físico e desgaste condizente com o uso do personagem.
- Superfícies ambientais (concreto, madeira, metal, vidro, asfalto úmido) com imperfeições físicas, poeira, microarranhões e resposta especular realista.

## 4. Anatomia Humana, Expressões e Movimento
- Proporções anatômicas rigorosas: mãos com cinco dedos bem articulados, postura cervical equilibrada, contato firme dos pés com o chão.
- Expressões faciais naturais e contidas: microexpressões nos olhos, pálpebras e comissuras labiais; evitar sorrisos congelados, olhar vítreo ou dramatização caricata.
- Movimentos humanos biomecanicamente plausíveis: transferência de peso, balanço natural dos braços, respiração perceptível e velocidade compatível com a duração do plano.

## 5. Profundidade de Campo, Composição e Física de Câmera
- Definir plano de foco explícito (foreground, sujeito principal ou background) compatível com abertura e distância focal.
- Composição ancorada em regra dos terços, linhas-guia, espaço de olhar (lookroom) e respiro superior (headroom) equilibrado.
- Movimentos de câmera com massa e inércia reais:
  - *Handheld*: micro-oscilação orgânica de operador, nunca tremor caótico.
  - *Dolly / Tracking*: aceleração e desaceleração suaves sobre trilhos.
  - *Estática / Tripé*: estabilidade absoluta sem deriva não intencional.

## 6. Coerência Cromática e Guardrails Negativos
- Trabalhar com paleta controlada (2 a 3 cores dominantes + acento discreto), evitando saturação neon gratuita ou HDR artificial.
- **Guardrails negativos obrigatórios** para compilação de prompts:
  - `plastic skin, wax figure, airbrushed face, CGI render, 3D octane aesthetic, oversaturated neon, HDR glow, uncanny valley, deformed hands, extra fingers, rubbery motion, morphing geometry, artificial lens flare, stock video look`
