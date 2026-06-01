# Nexus API

FastAPI service. See repo root `README.md` for stack overview.

## Local dev

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
alembic upgrade head
uvicorn nexus.main:app --reload
```

OpenAPI docs at `http://localhost:8000/docs`.

## Layout

```
src/nexus/
  core/         settings, logging, lifespan, exceptions
  db/           async engine, declarative base, ORM models
  schemas/      Pydantic v2 DTOs (request/response)
  repositories/ data-access layer (no business logic)
  services/    business logic / orchestration
  agents/      LangGraph nodes, graphs, state, checkpointer
  tools/       Tool ABC + Calculator + GoogleSearch impls
  rag/         PDF chunker, embedder, ingest, retriever
  events/      asyncio event bus + WS payload types
  api/v1/      REST routes + WebSocket
```
