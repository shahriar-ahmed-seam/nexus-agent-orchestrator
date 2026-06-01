"""Run repository — AgentRun + RunNodeState access."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..db.models.run import AgentRun, NodeStatus, RunNodeState, RunStatus


class RunRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, run_id: uuid.UUID) -> AgentRun | None:
        stmt = (
            select(AgentRun)
            .where(AgentRun.id == run_id)
            .options(selectinload(AgentRun.nodes))
        )
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def list(self, *, limit: int = 50, offset: int = 0) -> list[AgentRun]:
        stmt = (
            select(AgentRun)
            .order_by(AgentRun.created_at.desc())
            .limit(limit)
            .offset(offset)
            .options(selectinload(AgentRun.nodes))
        )
        return list((await self.session.execute(stmt)).scalars().all())

    async def create(self, run: AgentRun) -> AgentRun:
        self.session.add(run)
        await self.session.flush()
        return run

    async def update_status(
        self, run_id: uuid.UUID, status: RunStatus, *, error: str | None = None
    ) -> None:
        run = await self.session.get(AgentRun, run_id)
        if run is None:
            return
        run.status = status
        if error is not None:
            run.error = error

    async def set_result(self, run_id: uuid.UUID, result: dict) -> None:
        run = await self.session.get(AgentRun, run_id)
        if run is None:
            return
        run.result = result

    async def upsert_node(
        self,
        run_id: uuid.UUID,
        node_name: str,
        *,
        status: NodeStatus,
        output: str | None = None,
        tokens: int | None = None,
        extra: dict | None = None,
    ) -> RunNodeState:
        stmt = select(RunNodeState).where(
            RunNodeState.run_id == run_id, RunNodeState.node_name == node_name
        )
        existing = (await self.session.execute(stmt)).scalar_one_or_none()
        if existing is None:
            existing = RunNodeState(
                run_id=run_id,
                node_name=node_name,
                status=status,
                output=output,
                tokens=tokens or 0,
                extra=extra or {},
            )
            self.session.add(existing)
        else:
            existing.status = status
            if output is not None:
                existing.output = output
            if tokens is not None:
                existing.tokens = tokens
            if extra is not None:
                existing.extra = {**existing.extra, **extra}
        await self.session.flush()
        return existing
