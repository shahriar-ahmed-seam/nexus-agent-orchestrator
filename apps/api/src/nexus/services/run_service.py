"""Run service.

Creates an `AgentRun` row, kicks off the LangGraph execution as a background
asyncio task, and pumps streamed events into the EventBus + persists summary
node states. Routes return the run ID immediately; clients subscribe via WS
to follow progress.
"""

from __future__ import annotations

import asyncio
import uuid

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from ..agents.graphs.builder import build_graph
from ..agents.streaming import run_graph_streaming
from ..core.exceptions import NotFoundError
from ..core.logging import get_logger
from ..db.models.run import AgentRun, NodeStatus, RunStatus
from ..db.session import get_session_factory
from ..events.bus import EventBus, get_event_bus
from ..repositories.run_repo import RunRepository
from ..schemas.events import NodeStatusEvent
from ..schemas.run import RunCreate, RunRead

log = get_logger(__name__)


class RunService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = RunRepository(session)

    async def create(self, payload: RunCreate) -> RunRead:
        run = AgentRun(
            objective=payload.objective,
            graph_name=payload.graph_name,
            status=RunStatus.pending,
        )
        await self.repo.create(run)
        await self.session.commit()
        await self.session.refresh(run, attribute_names=["nodes"])
        # Fire-and-forget background execution.
        asyncio.create_task(
            _execute_run(run.id, payload.objective, payload.graph_name, get_event_bus())
        )
        return RunRead.model_validate(run)

    async def get(self, run_id: uuid.UUID) -> RunRead:
        run = await self.repo.get(run_id)
        if run is None:
            raise NotFoundError(f"run {run_id} not found")
        return RunRead.model_validate(run)

    async def list(self, *, limit: int = 50, offset: int = 0) -> list[RunRead]:
        runs = await self.repo.list(limit=limit, offset=offset)
        return [RunRead.model_validate(r) for r in runs]


async def _execute_run(
    run_id: uuid.UUID,
    objective: str,
    graph_name: str,
    bus: EventBus,
) -> None:
    """Background task: executes graph, persists nodes, updates run status."""
    factory: async_sessionmaker[AsyncSession] = get_session_factory()

    # Mark running.
    async with factory() as session:
        repo = RunRepository(session)
        await repo.update_status(run_id, RunStatus.running)
        await session.commit()

    # Subscribe to our own bus to mirror node-status events into the DB while
    # the graph runs. This keeps REST snapshots fresh between WS reconnects.
    consumer_task = asyncio.create_task(_persist_node_states(run_id, bus, factory))

    try:
        graph = build_graph(graph_name)
        result = await run_graph_streaming(
            graph=graph,
            run_id=run_id,
            objective=objective,
            graph_name=graph_name,
            bus=bus,
        )
        async with factory() as session:
            repo = RunRepository(session)
            await repo.set_result(run_id, _serialise_result(result))
            await repo.update_status(run_id, RunStatus.completed)
            await session.commit()
    except Exception as exc:
        log.exception("run.failed", run_id=str(run_id))
        async with factory() as session:
            repo = RunRepository(session)
            await repo.update_status(run_id, RunStatus.failed, error=str(exc))
            await session.commit()
    finally:
        consumer_task.cancel()
        try:
            await consumer_task
        except (asyncio.CancelledError, Exception):
            pass


async def _persist_node_states(
    run_id: uuid.UUID, bus: EventBus, factory: async_sessionmaker[AsyncSession]
) -> None:
    """Mirror NodeStatusEvent -> run_node_states rows."""
    async with bus.subscribe(run_id) as q:
        while True:
            event = await q.get()
            if not isinstance(event, NodeStatusEvent):
                continue
            try:
                async with factory() as session:
                    repo = RunRepository(session)
                    await repo.upsert_node(
                        run_id, event.node, status=NodeStatus(event.status)
                    )
                    await session.commit()
            except Exception:  # pragma: no cover
                log.exception("run.persist_node_failed", run_id=str(run_id))


def _serialise_result(result: dict) -> dict:
    """Strip non-JSON-safe values from the LangGraph final state."""
    out: dict = {}
    for k, v in result.items():
        try:
            import json

            json.dumps(v, default=str)
            out[k] = v
        except Exception:
            out[k] = str(v)
    return out
