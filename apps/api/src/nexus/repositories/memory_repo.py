"""Memory repository — long-term agent memory chunks."""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models.memory import MemoryChunk


class MemoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(
        self,
        content: str,
        embedding: list[float],
        *,
        kind: str = "observation",
        agent_id: uuid.UUID | None = None,
        run_id: uuid.UUID | None = None,
    ) -> MemoryChunk:
        chunk = MemoryChunk(
            content=content,
            embedding=embedding,
            kind=kind,
            agent_id=agent_id,
            run_id=run_id,
        )
        self.session.add(chunk)
        await self.session.flush()
        return chunk

    async def search(
        self,
        query_embedding: list[float],
        *,
        limit: int = 5,
        agent_id: uuid.UUID | None = None,
    ) -> list[tuple[MemoryChunk, float]]:
        distance = MemoryChunk.embedding.cosine_distance(query_embedding)
        stmt = select(MemoryChunk, distance.label("distance"))
        if agent_id is not None:
            stmt = stmt.where(MemoryChunk.agent_id == agent_id)
        stmt = stmt.order_by(distance).limit(limit)
        rows = (await self.session.execute(stmt)).all()
        return [(row[0], max(0.0, 1.0 - float(row[1]) / 2.0)) for row in rows]
