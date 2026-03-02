# Telecom Package Agent

[Chinese Version](README_zh.md)

An end-to-end telecom support application with:
- A FastAPI backend
- A React + Vite frontend
- An LLM-powered agent for package, usage, benefits, complaints, and renewal workflows

## Table of Contents
- Overview
- Core Features
- Diagrams
- Open-Source README
- Tech Stack
- Project Structure
- Prerequisites
- Configuration
- Quick Start
- Useful Commands
- API Groups
- Agent Scenarios
- Development Docs
- Troubleshooting

## Overview
This project helps telecom operators and developers test AI-assisted customer service flows, including:
- Chat consultation
- Phone number management
- Package management and assignment
- Benefits claiming
- Usage tracking
- Complaint handling and escalation

## Core Features
- AI chat assistant with intent routing:
  - package / usage / benefit / change / complaint / reminder
- Package management:
  - create, update, delete, paged query, detail
- Phone number management:
  - create, update, delete, paged query
- User-package relation management:
  - assign/switch package by user ID
  - current package detection by time validity
  - package history pagination
- Dashboard:
  - current package, usage summary, benefit summary, usage trend

## Diagrams

### Functional Business Flow (Mermaid)

```mermaid
flowchart TD
    OP[Operator] --> U1[Phone Number Management]
    OP --> P1[Package Management]
    U1 --> DBU[(User Table)]
    P1 --> DBP[(Package Table)]

    OP --> BIND[Bind Package to Phone]
    BIND --> REL[(UserPackage Relation)]
    REL --> VALID{Validity Window<br/>start_date <= now < end_date}

    CUST[End User] --> CHAT[Web Chat]
    CHAT --> INTENT{Intent Router}

    INTENT --> I1[Package Query / Recommend]
    INTENT --> I2[Usage Query / Warning / Top-up]
    INTENT --> I3[Benefits Query / Claim]
    INTENT --> I4[Package Change]
    INTENT --> I5[Complaint / Human Escalation]
    INTENT --> I6[Renewal Reminder]

    I1 --> DBP
    I1 --> REL
    I2 --> DBU
    I3 --> DBU
    I4 --> REL
    I5 --> DBC[(Complaint Table)]
    I6 --> REL

    CHAT --> RESP[Structured Response + Suggestions]
```

### System Architecture Flow (Mermaid)

```mermaid
flowchart LR
    subgraph Client
        BROWSER[Browser]
        FE[React + Vite Frontend]
    end

    subgraph API
        FASTAPI[FastAPI App]
        ROUTER[API Routers<br/>users/packages/benefits/usage/chat]
    end

    subgraph Agent
        CHATAPI[Chat Endpoint]
        AGENT[TelecomAgent]
        ROUTE[Global Intent Routing]
        HANDLERS[Domain Handlers<br/>package/usage/benefit/change/complaint/reminder]
        TOOLS[LangChain Tools]
    end

    subgraph Data
        MYSQL[(MySQL)]
        REDIS[(Redis)]
    end

    subgraph LLM
        OPENAI[OpenAI-Compatible LLM]
    end

    BROWSER --> FE
    FE --> FASTAPI
    FASTAPI --> ROUTER

    ROUTER --> MYSQL
    ROUTER --> CHATAPI
    CHATAPI --> AGENT
    AGENT --> ROUTE
    ROUTE --> HANDLERS
    AGENT --> TOOLS
    HANDLERS --> MYSQL
    TOOLS --> MYSQL
    AGENT <--> REDIS
    AGENT --> OPENAI

    FASTAPI --> FE
```

## Open-Source README
For an external/open-source focused version (including business and architecture diagrams):
- [README.opensource.md](README.opensource.md)

## Tech Stack
- Backend:
  - Python, FastAPI, SQLAlchemy, Alembic, Redis, LangChain
- Frontend:
  - React 18, TypeScript, Vite 5, Tailwind CSS, Ant Design, Axios
- Database:
  - MySQL

## Project Structure
```text
telecom-package-agent/
├── backend/
│   ├── app/
│   │   ├── api/               # REST endpoints
│   │   ├── agent/             # agent, tools, prompt, intent handlers
│   │   ├── core/              # config
│   │   ├── models/            # SQLAlchemy models
│   │   ├── schemas/           # Pydantic schemas
│   │   └── services/          # business logic
│   ├── requirements.txt
│   ├── start                  # backend process manager (recommended)
│   └── start.sh               # compatibility wrapper -> ./start
├── frontend/
│   ├── src/
│   └── package.json
├── migrations/                # Alembic migrations
├── scripts/
│   ├── init_db.sql
│   └── test_llm_connectivity.py
└── docs/
    ├── backend-dev.md
    ├── frontend-dev.md
    └── agent-scenarios.md
```

## Prerequisites
- Python 3.10+ (recommended 3.11+)
- Node.js 18+
- Yarn 1.22+
- MySQL 5.7+ / 8.0+
- Redis 5.0+ (recommended; used for chat memory/history)

## Configuration
Create `.env` in project root (or `backend/.env`).

```env
# Backend
SQLALCHEMY_DATABASE_URI=mysql+pymysql://<user>:<password>@localhost:3306/telecom_package_agent?charset=utf8mb4
REDIS_URL=redis://localhost:6379/0
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
LLM_API_KEY=sk-xxxx
# Optional (override provider default endpoint)
# LLM_BASE_URL=https://your-openai-compatible-host/v1

# Optional backend metadata
APP_NAME=telecom-package-agent
API_V1_PREFIX=/api/v1

# Frontend
VITE_API_BASE_URL=http://localhost:8005
```

Notes:
- Supported OpenAI-compatible providers (`LLM_PROVIDER`):
  - `openai`, `deepseek`, `kimi`, `zhipu`, `bailian`, `volcengine`, `openrouter`, `groq`, `together`, `fireworks`
- API key resolution order:
  - `LLM_API_KEY` -> provider-specific key -> `OPENAI_API_KEY`
- Base URL resolution order:
  - `LLM_BASE_URL` -> `OPENAI_BASE_URL` -> provider default URL
- Backward compatibility:
  - Existing `OPENAI_API_KEY` / `OPENAI_BASE_URL` are still supported.

## Quick Start

### 1) Backend setup
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Initialize database
From project root:
```bash
mysql -u root -p < scripts/init_db.sql
PYTHONPATH=backend backend/.venv/bin/python -m alembic upgrade head
```

### 3) Start backend
```bash
cd backend
chmod +x start
./start start
```

Backend default URL:
- `http://localhost:8005`
- Health: `http://localhost:8005/health`
- Swagger: `http://localhost:8005/docs`

### 4) Frontend setup and run
From project root:
```bash
cd frontend
yarn install
yarn dev
```

Frontend default URL:
- `http://localhost:5173`

## Useful Commands

### Backend process manager
```bash
cd backend
./start start
./start status
./start restart
./start stop
```

### Frontend
```bash
cd frontend
yarn dev
yarn build
yarn preview
```

### LLM connectivity test
From project root:
```bash
python3 scripts/test_llm_connectivity.py
python3 scripts/test_llm_connectivity.py --model deepseek-chat
```

## API Groups
Main API prefix: `/api/v1`

- Users / phone numbers:
  - `/users` (paged list + CRUD)
- Packages:
  - `/packages` (list + CRUD + recommend + paged)
- User package relation:
  - `/users/{user_id}/packages/current`
  - `/users/{user_id}/packages/history`
  - `/users/{user_id}/packages/assign`
- Benefits:
  - `/benefits/pending/{user_id}`
  - `/benefits/claim`
- Usage:
  - `/usage/current/{user_id}`
  - `/usage/history/{user_id}`
- Chat:
  - `/chat`
  - `/chat/transfer-human`
  - `/chat/history/{session_id}`

## Agent Scenarios
A full scenario matrix and sample cases are documented here:
- [docs/agent-scenarios.md](docs/agent-scenarios.md)

## Development Docs
- Backend setup and workflow:
  - [docs/backend-dev.md](docs/backend-dev.md)
- Frontend setup and workflow:
  - [docs/frontend-dev.md](docs/frontend-dev.md)

## Troubleshooting
- Backend says `Address already in use`:
  - run `./backend/start stop`, then retry
- Chat endpoint fails:
  - verify `LLM_PROVIDER`, `LLM_MODEL`, `LLM_API_KEY` (or provider key), and `LLM_BASE_URL`
  - run `python3 scripts/test_llm_connectivity.py`
- Frontend cannot reach backend:
  - check `VITE_API_BASE_URL` (should match backend, default `8005`)
  - ensure backend is running
- Python typing errors on startup:
  - use Python 3.10+ in backend virtual environment
