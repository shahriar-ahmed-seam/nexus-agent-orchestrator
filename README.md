<div align="center">

# Nexus Agent Orchestrator

**A production-grade platform for orchestrating autonomous AI agents that plan, research, code, and self-critique — with a real-time visual graph, RAG over your documents, and safe tool use.**

[![CI](https://github.com/shahriar-ahmed-seam/nexus-agent-orchestrator/actions/workflows/ci.yml/badge.svg)](https://github.com/shahriar-ahmed-seam/nexus-agent-orchestrator/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](https://www.python.org/)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-000000.svg)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-async-009688.svg)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-orchestration-1c3c3c.svg)](https://langchain-ai.github.io/langgraph/)

</div>

---

Nexus runs a multi-agent **LangGraph** workflow (`planner → researcher → coder → critic`) and streams every token, node transition, and edge traversal to a **React Flow** canvas over WebSockets. It ships with retrieval-augmented generation over uploaded PDFs (pgvector + HNSW), an extensible tool layer, and a strict service-oriented backend.

The entire stack runs **end-to-end with zero API keys** — missing credentials transparently fall back to a deterministic local LLM and hash-based embeddings, so you can clone and run it offline in minutes.

## Highlights

- **Multi-agent orchestration** — a typed LangGraph state machine with pluggable nodes and an optional Postgres checkpointer.
- **Real-time streaming UI** — `astream_events` is fanned out through an in-process asyncio event bus to a per-run WebSocket, with server-side token coalescing for a steady frame rate under load.
- **Surgical frontend re-renders** — high-frequency stream state lives in an external store consumed via `useSyncExternalStore` keyed by node id, so a token for node A never re-renders node B, the canvas, or the page shell.
- **RAG built in** — token-aware chunking (tiktoken), dual embedder, PDF ingestion, and cosine-similarity retrieval over pgvector with HNSW indexes.
- **Safe tool use** — a `Tool` ABC + registry exposing OpenAI-compatible specs; the calculator evaluates via an AST whitelist (no `eval`/`exec`).
- **Offline-first** — no `OPENAI_API_KEY`? Deterministic `FakeListChatModel` + `HashEmbedder`. No `GOOGLE_API_KEY`? Fixture-based search. Full graph still executes.

## Tech stack

| Layer    | Technology |
| -------- | ---------- |
| Frontend | Next.js 14 (App Router) · TypeScript (strict) · Tailwind · React Flow · Zustand |
| Backend  | FastAPI (async) · SQLAlchemy 2 · Alembic · Pydantic v2 · structlog |
| Agents   | LangChain · LangGraph · pluggable LLM provider (OpenAI or local fake) |
| Storage  | PostgreSQL 16 · pgvector (HNSW) · pg_trgm |
| Tooling  | pnpm workspace · Hatch · Ruff · mypy · pytest · GitHub Actions |

## Architecture at a glance

```
            ┌──────────────────────────── Next.js 14 dashboard ───────────────────────────┐
            │  React Flow canvas · per-node render islands · Zustand (cold UI state)        │
            └───────────────▲──────────────────────────────────────────────▲───────────────┘
                  REST (typed client)                            WebSocket (typed events)
            ┌───────────────┴──────────────────────────────────────────────┴───────────────┐
            │  FastAPI  ·  routes → services → repositories → ORM models                     │
            │                                                                                │
            │   LangGraph orchestrator      EventBus            RAG              Tools        │
            │   planner→researcher→         astream_events →    chunk·embed·     calculator·  │
            │   coder→critic                typed events → WS   ingest·retrieve  search       │
            └───────────────────────────────────────▲──────────────────────────────────────┘
                                       PostgreSQL 16 + pgvector (HNSW) + pg_trgm
```

Deeper design notes — state-isolation strategy, backend layering rules, the streaming bridge, and offline fallbacks — live in [`docs/ARCHITECTURE.md`](./docs/ARCHITECTURE.md).

## Repository layout

```
apps/
  api/                 FastAPI service — REST + WebSocket, LangGraph, RAG, tools
    src/nexus/
      core/            settings, logging, lifespan, exception hierarchy
      db/              async engine, declarative base, ORM models
      schemas/         Pydantic v2 DTOs + discriminated stream-event union
      repositories/    data-access layer (no business logic)
      services/        business logic / orchestration
      agents/          LangGraph state, nodes, graphs, streaming bridge
      tools/           Tool ABC + registry, calculator, google search
      rag/             chunker, embedder, ingest, retriever
      events/          asyncio event bus
      api/v1/          REST routes + per-run WebSocket
    migrations/        Alembic config + initial migration
    tests/             unit tests
  web/                 Next.js 14 dashboard
    src/
      app/             App Router pages (overview, runs, agents, documents, tools)
      components/      graph, layout, panels, streaming, ui primitives
      streams/         external stores + singleton WS client (high-frequency state)
      stores/          Zustand stores (low-frequency UI state)
      hooks/           useNodeStream / useRunStream / useRunLifecycle
      lib/             typed API client, formatters
      types/           API + event DTOs
infra/
  docker-compose.yml   pgvector/pg16 + api + web
  postgres/init.sql    CREATE EXTENSION vector, pg_trgm
docs/
  ARCHITECTURE.md      design decisions and rationale
.github/workflows/
  ci.yml               lint + typecheck + test + build for api and web
```

## Quickstart

Requires Docker, Python 3.10+, Node 18+, and pnpm. No LLM keys are needed for a full local run.

### 1. Database

```bash
cp .env.example .env
docker compose -f infra/docker-compose.yml up -d db
```

### 2. Backend

```bash
cd apps/api
python -m venv .venv && . .venv/bin/activate     # Windows: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
alembic upgrade head
uvicorn nexus.main:app --reload
```

OpenAPI docs at <http://localhost:8000/docs>.

### 3. Frontend

```bash
cd apps/web
pnpm install
pnpm dev
```

Open <http://localhost:3000>, enter an objective, and watch the agent graph execute live.

### Full stack via Docker

```bash
docker compose -f infra/docker-compose.yml up --build
```

## Configuration

Every setting is environment-driven; see [`.env.example`](./.env.example) for the annotated reference. The most relevant toggles:

| Variable | Default | Purpose |
| -------- | ------- | ------- |
| `OPENAI_API_KEY` | _empty_ | When set, uses ChatOpenAI + OpenAI embeddings; otherwise local deterministic fallbacks. |
| `GOOGLE_API_KEY` / `GOOGLE_CSE_ID` | _empty_ | Enables live Google search; otherwise offline fixtures. |
| `NEXUS_TOKEN_COALESCE_MS` | `30` | Server-side token batching window for the WebSocket stream. |
| `DATABASE_URL` | local pgvector | Async SQLAlchemy URL (Alembic derives the sync URL automatically). |

## Testing

```bash
# Backend
cd apps/api
ruff check . && pytest        # lint + unit tests

# Frontend
cd apps/web
pnpm lint && pnpm typecheck && pnpm build
```

## Roadmap

- Wire `AsyncPostgresSaver` into `RunService` so runs survive API restarts.
- Integration tests against a docker-compose pgvector container.
- Generate the TypeScript API client from the OpenAPI schema (replacing the hand-typed DTOs).
- Agent-creation form in the UI (CRUD is currently API-only).

## License

[MIT](./LICENSE)
