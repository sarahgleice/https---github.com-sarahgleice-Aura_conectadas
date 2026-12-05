---
name: visual-continuity
version: 1.0.0
description: Controle rigoroso de identidade visual entre cenas por meio da Character Bible, Environment Bible e referências aprovadas como fonte de verdade.
---

# Skill 02 — Visual Continuity

Esta Skill governa a consistência visual e narrativa entre todas as cenas de um projeto no **IRA FLOW**. Nenhuma geração audiovisual pode divergir das especificações visuais aprovadas sem autorização explícita da direção.

## 1. Princípio da Fonte de Verdade Visual
- Todas as referências visuais marcadas como **Aprovadas (`is_source_of_truth = true`)**, bem como os registros aprovados na **Character Bible** e **Environment Bible**, constituem a fonte canônica de verdade do projeto.
- Agentes de planejamento e compilação de prompt **não podem inventar, substituir ou alterar** traços físicos, figurino, arquitetura ou paleta estabelecidos sem registro explícito de revisão autorizada em `ProjectMemory` e `RevisionHistory`.

## 2. Character Bible (Bíblia de Personagens)
Cada personagem recorrente deve possuir especificação imutável por bloco narrativo contendo:
- **Identidade e papel narrativo**: nome canônico e função na história.
- **Idade aparente**: faixa etária exata e sinais compatíveis de maturidade.
- **Características físicas**: estrutura facial, tom de pele, cor/formato dos olhos, porte físico, altura relativa, marcas distintivas (cicatrizes, sardas, barba).
- **Cabelo**: cor, comprimento, textura, penteado padrão e eventuais variações autorizadas por cena.
- **Vestuário canônico**: peças exatas (cores, tecidos, caimento, estado de conservação).
- **Acessórios persistentes**: relógio, óculos, joias, mochila, armas ou objetos pessoais.
- **Regras de continuidade**: estado físico contínuo entre cenas (ex.: roupa molhada pela chuva na cena 03 deve permanecer úmida na cena 04).

## 3. Environment Bible (Bíblia de Ambientes)
Cada locação recorrente deve definir:
- **Identidade espacial e arquitetura**: estilo construtivo, dimensões percebidas, materiais predominantes e layout dos elementos principais.
- **Objetos importantes (Props)**: posição fixa de móveis, veículos, portas, janelas e objetos narrativos críticos.
- **Iluminação base**: fontes naturais e práticas do local, direção dominante da luz.
- **Horário e condições ambientais**: amanhecer, meio-dia, golden hour, noite, chuva, neblina, vento, temperatura visual.
- **Paleta cromática do ambiente**: tons estruturais e atmosfera.

## 4. Regras de Continuidade Entre Cenas Adjacentes
Ao revisar ou encadear cenas em sequência, verificar obrigatoriamente:
1. **Continuidade de personagem**: presença de todos os personagens citados na ação com figurino, cabelo e acessórios compatíveis com a Character Bible.
2. **Continuidade de ambiente e tempo**: progressão temporal lógica (sem saltos abruptos de dia para noite sem transição narrativa) e coerência climática.
3. **Continuidade de props**: objetos segurados ou deslocados mantêm posição lógica na cena seguinte.
4. **Eixo de câmera e direção de olhar (Regra dos 180°)**: preservar orientação espacial entre cortes para não desorientar o espectador.
5. **Registro de desvios**: qualquer inconsistência detectada deve gerar alerta explícito em `continuity_warnings` e impedir aprovação automática até correção ou justificativa.
