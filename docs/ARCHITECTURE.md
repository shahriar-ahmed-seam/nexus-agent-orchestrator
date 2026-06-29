# Architecture

This document explains the design decisions behind Nexus and the rationale for each. It assumes familiarity with the [README](../README.md).

## Backend layering

The API follows a strict, one-directional dependency flow:

```
routes → services → repositories → ORM models
```

- **Routes** speak only Pydantic schemas. They never touch the ORM directly.
- **Services** hold business logic and orchestration. They translate between schemas and models and own transactions.
- **Repositories** are pure data access — query construction and persistence, no business rules.
- **Models** never leak past the service layer.

Each request gets its own async SQLAlchemy session via dependency injection, scoped to the request lifecycle.

A single domain exception hierarchy (`NexusError → NotFoundError | ConflictError | ValidationError | ToolError | AgentError`) is mapped to JSON HTTP responses by one exception handler, so services raise domain errors without knowing about HTTP.

## Agent orchestration

The default graph is a linear LangGraph state machine:

```
planner → researcher → coder → critic → END
```

State is a `TypedDict` (`OrchestratorState`) carrying the objective plus accumulating `plan`, `research`, `code`, `critique`, `final`, and `messages`. Nodes are async and return partial state updates that LangGraph merges.

The LLM is resolved through a single provider function:

- `OPENAI_API_KEY` present → `ChatOpenAI`.
- Otherwise → a deterministic `FakeListChatModel`, so the graph executes identically offline and in tests.

`build_graph(name, checkpointer=...)` accepts an optional Postgres checkpointer. It is wired through but not yet passed by `RunService` (see Roadmap) to keep run-start latency low on the offline demo path.

## The streaming bridge

LangGraph emits fine-grained events via `astream_events`. These are translated into a typed, discriminated `RunStreamEvent` union and published to an in-process **asyncio event bus**.

The event bus uses **bounded per-subscriber queues with drop-oldest backpressure**: if a slow WebSocket client fills its queue, the oldest event is discarded rather than stalling the producer. This is safe because the client can always re-fetch authoritative state over REST — the stream is an optimization, not the source of truth.

The WebSocket handler (`/api/v1/ws/runs/{run_id}`) coalesces token deltas within a configurable window (`NEXUS_TOKEN_COALESCE_MS`, default 30 ms). This caps the client at a steady ~33 events/second/node regardless of how fast the provider emits tokens.

## Frontend state isolation

This is the centerpiece of the UI architecture. The goal: a token arriving for one node re-renders **only** that node — never its siblings, the canvas wrapper, the page shell, or any panel.

State is split by update frequency:

- **High-frequency stream state** (token deltas, node status) lives in external mutable registries outside React:
  - `streams/nodeStateRegistry.ts` — a `Map` of per-node snapshots; a mutation notifies only the listeners subscribed to that specific node id.
  - `streams/streamBus.ts` — a separate run-level store for lifecycle and edge pings.
  - `streams/ws-client.ts` — a singleton WebSocket that dispatches events into the registries and never touches React.
- **Low-frequency UI state** (selection, panels, theme) lives in **Zustand** (`stores/`).

Components subscribe through `useSyncExternalStore`:

- `hooks/useNodeStream.ts` is keyed by `nodeId`, so `<AgentNode id="A">` only re-renders when node A changes.
- `hooks/useRunStream.ts` is a separate run-level subscription.

A boundary rule keeps the two worlds apart: `streams/` is never imported into `stores/`, so streams cannot trigger Zustand updates and cause cascade renders. `AgentNode` is `React.memo`'d, and the thinking trace uses `useDeferredValue` so token paint never competes with input or scroll.

## RAG pipeline

1. **Chunk** — token-aware splitting with tiktoken (`cl100k_base`), with overlap.
2. **Embed** — `OpenAIEmbeddings` when a key is present, otherwise a deterministic `HashEmbedder` producing unit-norm vectors of the configured dimension.
3. **Ingest** — PDFs are parsed, chunked, embedded, and stored as `DocumentChunk` rows.
4. **Retrieve** — cosine similarity over pgvector with HNSW indexes.

The same dual-provider strategy as the LLM keeps retrieval deterministic and key-free in local development.

## Tools

Tools implement a small `Tool` ABC and register into a registry that exposes OpenAI-compatible function specs. Two are shipped:

- **Calculator** — evaluates arithmetic via an AST whitelist (binary/unary ops, numeric constants, parentheses). No `eval`/`exec`; anything outside the whitelist raises.
- **GoogleSearch** — calls the Custom Search API when configured, otherwise returns a deterministic offline fixture.

## Persistence

Async SQLAlchemy 2 with an asyncpg driver. ORM models: `Agent`, `AgentRun`, `RunNodeState`, `RunMessage`, `Document`, `DocumentChunk` (pgvector `Vector` + HNSW), and `MemoryChunk` (pgvector + HNSW). Schema is managed by Alembic; the initial migration covers all tables, enums, and vector indexes.

## Observability

structlog provides structured logging — a human-readable console renderer in development and JSON in production.
