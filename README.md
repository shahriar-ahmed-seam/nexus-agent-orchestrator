# Nexus Agent Orchestrator

Production-grade framework for managing autonomous AI agents that plan, code,
debug, and deploy. Built around LangGraph orchestration with a real-time
visual graph view, RAG over uploaded PDFs, and structured tool use.

## Stack

| Layer    | Tech                                                |
| -------- | --------------------------------------------------- |
| Frontend | Next.js 14 (App Router) · TypeScript · Tailwind · shadcn/ui · React Flow · Zustand |
| Backend  | FastAPI (async) · SQLAlchemy 2 · Alembic · Pydantic v2 |
| Agents   | LangChain · LangGraph · pluggable LLM (OpenAI or fake-local) |
| Storage  | PostgreSQL 16 · pgvector (HNSW) · pg_trgm           |

## Quickstart

```bash
# 1. Bring up postgres + pgvector
cp .env.example .env
docker compose -f infra/docker-compose.yml up -d db

# 2. Backend
cd apps/api
python -m venv .venv && . .venv/Scripts/activate   # PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
alembic upgrade head
uvicorn nexus.main:app --reload

# 3. Frontend
cd ../web
pnpm install
pnpm dev
```

Visit http://localhost:3000.

## Repo layout

```
apps/
  api/        FastAPI service — REST + WebSocket
  web/        Next.js 14 dashboard
infra/
  docker-compose.yml  postgres+pgvector, api, web
  postgres/init.sql   CREATE EXTENSION vector
packages/
  shared-types/       OpenAPI → TypeScript DTOs (generated)
scripts/              tooling (openapi gen, seed)
```

## Architecture notes

- **State isolation (frontend):** high-frequency stream events (token deltas,
  node status) live in an external mutable registry consumed via
  `useSyncExternalStore` per node-id. Low-frequency UI state (selection,
  panels, theme) lives in Zustand. Streams never write to Zustand.
- **Layering (backend):** routes → services → repositories → models. Routes
  speak only Pydantic schemas; models never leak past services.
- **LangGraph:** orchestrator graph (`planner → researcher → coder → critic`)
  with Postgres checkpointer; events stream over the per-run WebSocket via
  `astream_events` fanned out through an in-process asyncio event bus.
- **Offline-friendly defaults:** missing `OPENAI_API_KEY` → deterministic
  `FakeListLLM` + hash-embedded vectors. Missing `GOOGLE_API_KEY` →
  fixture-based search results. The whole stack runs end-to-end without keys.

## Status

See `STATUS.md` for the current build state, what's verified, what's stubbed,
and the next steps. See `overnight_error_log.txt` for any components that
were deferred.
