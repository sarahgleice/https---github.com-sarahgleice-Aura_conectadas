# IRA FLOW — AI Cinematic Production Studio (MVP 0.2)

**IRA FLOW** é um estúdio local de produção audiovisual inteligente orientado por 6 agentes coordenados de IA via OpenRouter, regras permanentes de realismo cinematográfico e controle estrito de continuidade visual.

> **Escopo honesto do MVP 0.2**: O sistema executa criação de projetos, versionamento de roteiros, análise assíncrona com progresso em tempo real pelos 6 agentes (`Script Analyst`, `Creative Director`, `Scene Architect`, `Visual Supervisor`, `Cinematographer`, `Prompt Engineer`), Memória Visual v1 isolada por projeto com proteção contra sobrescrita de itens aprovados, storyboard completo editável (com aprovação, rejeição e reinterpretação individual por IA) e preparação validada de jobs. A geração real de vídeo e montagem FFmpeg permanecem para as fases seguintes.

---

## Estrutura do Projeto

```text
Ira-Flow/
├── .agents/skills/
│   ├── cinematic-realism/SKILL.md
│   ├── visual-continuity/SKILL.md
│   └── cinematic-direction/SKILL.md
├── backend/
│   ├── alembic/
│   ├── app/
│   │   ├── api/
│   │   ├── agents/
│   │   ├── core/
│   │   ├── database/
│   │   ├── models/
│   │   ├── providers/
│   │   ├── schemas/
│   │   └── services/
│   └── tests/
├── frontend/
│   └── src/
│       ├── app/
│       ├── components/
│       ├── features/
│       ├── services/
│       └── types/
├── storage/
│   ├── projects/
│   ├── references/
│   ├── generated/
│   └── exports/
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATABASE.md
│   ├── AI_AGENTS.md
│   ├── VIDEO_PROVIDERS.md
│   └── PRODUCT_VISION.md
├── scripts/
│   ├── dev-backend.ps1
│   └── dev-frontend.ps1
├── .env.example
└── .gitignore
```

---

## Pré-requisitos

- **Python 3.11+** (com `venv` ou `virtualenv`)
- **Node.js 20+** e **npm**
- **Chave OpenRouter** (`OPENROUTER_API_KEY`) para executar análise real de roteiros por IA
- **FFmpeg** *(opcional no MVP 0.1; necessário em fases futuras de montagem)*

---

## Instalação e Configuração Local

### 1. Variáveis de Ambiente

Na raiz `Ira-Flow/`, copie `.env.example` para `.env`:

```powershell
Copy-Item .env.example .env
```

Edite `.env` e adicione sua `OPENROUTER_API_KEY` (obtenha em `https://openrouter.ai/keys`). Nunca versione `.env`.

### 2. Backend (FastAPI + SQLite + Alembic)

```powershell
cd backend
python -m virtualenv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

> **Nota**: Caso o Python instalado possua o módulo padrão `venv`, `python -m venv .venv` também funciona normalmente.

A API ficará disponível em `http://127.0.0.1:8000` (Swagger em `http://127.0.0.1:8000/docs`).

### 3. Frontend (Next.js + TypeScript + Tailwind CSS)

Em outro terminal:

```powershell
cd frontend
npm install
npm run dev
```

A interface do estúdio abrirá em `http://localhost:3000`.

---

## Executando os Testes

```powershell
cd backend
.\.venv\Scripts\pytest.exe -v
```

---

## Documentação Técnica

- [Arquitetura do Sistema](docs/ARCHITECTURE.md)
- [Modelagem de Banco de Dados](docs/DATABASE.md)
- [Arquitetura de Agentes e Skills](docs/AI_AGENTS.md)
- [Pesquisa e Integração de Provedores de Vídeo](docs/VIDEO_PROVIDERS.md)
- [Visão de Produto](docs/PRODUCT_VISION.md)
