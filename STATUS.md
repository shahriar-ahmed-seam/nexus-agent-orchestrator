# Build Status

Snapshot of what's implemented, what's verified, and what's left. Read alongside
`README.md` and `overnight_error_log.txt`.

## Verified green ✓

- **Backend unit tests** — 21/21 passing (`pytest tests/unit`).
  - Calculator: arithmetic + safety + division-by-zero
  - Chunker: empty / short / overlapping / invalid params
  - Event bus: subscribe/publish/isolation/drop-oldest
  - Hash embedder: dimension / unit-norm / determinism / distinct inputs
- **Backend full import** — `from nexus.main import app` imports cleanly with
  the full LangChain/LangGraph/SQLAlchemy/pgvector dep set installed.
  `app.routes` resolves 21 endpoints; `build_graph("orchestrator")` compiles
  with the expected `planner → researcher → coder → critic` topology.
- **Backend offline end-to-end** — orchestrator graph executes against
  `FakeListChatModel` (no OPENAI_API_KEY required), produces a final state
  with `plan`, `research`, `code`, `critique`, `final`, `messages`.
- **Frontend typecheck** — `pnpm typecheck` (strict TypeScript) passes.
- **Frontend production build** — `pnpm build` compiles all 8 routes with
  static optimisation. Zero errors / warnings.

## Implemented

### Backend (`apps/api`)
- Async SQLAlchemy 2 engine + per-request session DI.
- ORM models: Agent, AgentRun, RunNodeState, RunMessage, Document,
  DocumentChunk (pgvector `Vector(1536)` + HNSW index), MemoryChunk
  (pgvector + HNSW).
- Pydantic v2 schemas for all DTOs and a discriminated `RunStreamEvent`
  union for WS payloads.
- Repositories (data access only) for agent / run / document / memory.
- Services for agent / run / document / memory.
- LangGraph orchestrator: planner → researcher → coder → critic with a
  TypedDict shared state and a pluggable LLM provider (ChatOpenAI when
  `OPENAI_API_KEY` is set, deterministic FakeListChatModel otherwise).
- Tools: Calculator (AST whitelist), GoogleSearch (CSE API + offline
  fixture fallback), Tool ABC + registry exposing OpenAI-compatible specs.
- RAG: token-aware chunker (tiktoken cl100k_base), dual embedder
  (OpenAIEmbeddings or deterministic HashEmbedder), PDF ingest pipeline,
  cosine-similarity retriever.
- Asyncio EventBus (bounded queues, drop-oldest backpressure) bridging
  LangGraph `astream_events` → typed events → WS subscribers.
- REST routes: `/api/v1/health`, `/agents` (CRUD), `/runs` (POST/GET/list),
  `/documents` (upload/list/get/search), `/memory/search`, `/tools`.
- WebSocket: `/api/v1/ws/runs/{run_id}` with server-side token coalescing
  (`NEXUS_TOKEN_COALESCE_MS`, default 30 ms) so the client receives a
  steady ≤33 events/s/node regardless of provider speed.
- Alembic config + initial migration covering all tables, enums, and
  pgvector HNSW indexes.
- Domain exception hierarchy (`NexusError → NotFoundError | ConflictError
  | ValidationError | ToolError | AgentError`) mapped to JSON HTTP errors.
- structlog JSON logging (console renderer in dev, JSON in prod).
- Dockerfile for slim Python 3.11 deployment image.

### Frontend (`apps/web`)
- Next.js 14 App Router, strict TypeScript, Tailwind, dark theme tokens.
- **State isolation architecture (the centerpiece):**
  - `streams/nodeStateRegistry.ts` — external mutable Map of per-node
    snapshots; mutations notify only listeners for that specific node.
  - `streams/streamBus.ts` — separate run-level external store for
    lifecycle/edge pings.
  - `streams/ws-client.ts` — singleton WebSocket dispatching events into
    the registries; never touches React.
  - `hooks/useNodeStream.ts` — `useSyncExternalStore` keyed by `nodeId`,
    so a token arriving for node A re-renders only `<AgentNode id="A">`,
    never siblings, the canvas wrapper, the page shell, or any panel.
  - `hooks/useRunStream.ts` — separate subscription for run-level state.
  - `stores/ui-store.ts` + `stores/selection-store.ts` (Zustand) for
    cold UI state; lint-style boundary forbids importing `streams/` into
    `stores/`.
- Components:
  - `layout/AppShell` (sidebar + topbar + main + detail panel, animated
    width transitions, no layout thrashing on stream events)
  - `layout/Sidebar`, `layout/TopBar` with live status badge
  - `graph/AgentGraphCanvas` (React Flow + custom node type)
  - `graph/AgentNode` — `React.memo`'d render island with isolated
    subscription, animated status ring, last-180-char token tail
  - `streaming/ThinkingTrace` — node selector + `useDeferredValue` token
    stream so paint never competes with input/scroll
  - `panels/RunDetailPanel` — run metadata, recent edge traversals,
    embedded thinking trace
  - UI primitives: `button` (CVA variants), `card`, `form` (Input,
    Textarea, Label, Badge)
- Pages: `/` overview (objective + start run + live graph), `/runs`,
  `/runs/[runId]`, `/agents`, `/documents` (PDF upload), `/tools`.
- Typed API client (`lib/api-client.ts`) covering every backend endpoint.
- Multi-stage Dockerfile.

### Infra
- `infra/docker-compose.yml` — pgvector/pgvector:pg16 with healthcheck,
  api service, web service.
- `infra/postgres/init.sql` enables `vector` and `pg_trgm` extensions on
  first container start.
- `.env.example` documenting every variable with safe defaults.

## What's stubbed / deferred (all non-blocking)

- **OpenAPI → TS codegen** (`packages/shared-types`) — `apps/web` has
  hand-typed DTOs in `src/types/api.ts` mirroring Pydantic schemas.
  Replace with auto-generated artifact once CI is wired (`scripts/
  gen-openapi-types.sh` is referenced in README but not yet implemented).
- **CI workflows** (`.github/workflows/api.yml`, `web.yml`) — placeholder
  paths in README; not implemented.
- **Live database tests** — only pure-unit tests run. Integration tests
  against pgvector require `docker compose up -d db` first; structure is
  in place under `apps/api/tests/integration/` but no tests yet.
- **LangGraph Postgres checkpointer** — wired through `build_graph(name,
  checkpointer=...)` but not currently passed in by `RunService`. Adding
  it requires an async psycopg pool wired into the lifespan; deferred to
  keep run-start latency low for the offline demo path.
- **Auth** — none. The API is intended behind a proxy in production.
- **Frontend OpenAPI client generation** — manual types only.

## How to run locally (Windows / PowerShell)

```powershell
# 1. Postgres + pgvector
Copy-Item .env.example .env
docker compose -f infra/docker-compose.yml up -d db

# 2. API
cd apps/api
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
alembic upgrade head
uvicorn nexus.main:app --reload

# 3. Web (separate terminal)
cd apps/web
pnpm install
pnpm dev
```

Then open http://localhost:3000.

Without `OPENAI_API_KEY` and `GOOGLE_API_KEY` the app still runs end-to-end:
the LLM swaps to `FakeListChatModel`, embeddings to `HashEmbedder`, and
GoogleSearch returns deterministic offline fixtures.

## Commit history (logical chunks)

```
chore: scaffold monorepo (gitignore, env, infra, README)
feat(api): pyproject, Dockerfile, core, async db session, ORM models
feat(api): pydantic schemas, asyncio event bus, repositories
feat(api): tools (Calculator, GoogleSearch), RAG (chunker, embedder, ...)
feat(api): LangGraph agents (state, llm, nodes, orchestrator graph, streaming)
feat(api): services, REST routes, per-run WebSocket, lifespan, FastAPI app
feat(api): alembic config + initial migration
test(api): unit tests for calculator, chunker, event bus, hash embedder
refactor(api): decouple package __init__ files
feat(web): Next.js scaffold + state architecture
feat(web): UI primitives, layout, graph, streaming, dashboard pages
fix(web): drop invalid status comparisons; replace asChild Button
```

## Next steps (in priority order)

1. Wire `AsyncPostgresSaver` checkpointer into `RunService` so runs survive
   API restarts.
2. Add integration tests against a docker-compose pgvector container.
3. Implement `scripts/gen-openapi-types.sh` and replace manual
   `src/types/api.ts` with the generated artifact.
4. Add `.github/workflows/{api,web}.yml` (lint + test + build).
5. Add an Agents creation form in the UI (currently CRUD is API-only).
