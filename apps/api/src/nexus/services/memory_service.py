"""Memory service — vector search over long-term agent memory."""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from ..rag.embedder import get_embedder
from ..repositories.memory_repo import MemoryRepository
from ..schemas.document import MemorySearchHit, MemorySearchRequest


class MemoryService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = MemoryRepository(session)

    async def search(self, payload: MemorySearchRequest) -> list[MemorySearchHit]:
        embedder = get_embedder()
        emb = await embedder.embed_one(payload.query)
        hits = await self.repo.search(emb, limit=payload.limit, agent_id=payload.agent_id)
        return [
            MemorySearchHit(
                id=chunk.id,
                content=chunk.content,
                kind=chunk.kind,
                score=score,
                agent_id=chunk.agent_id,
                run_id=chunk.run_id,
            )
            for chunk, score in hits
        ]

    async def add(
        self,
        content: str,
        *,
        kind: str = "observation",
        agent_id: uuid.UUID | None = None,
        run_id: uuid.UUID | None = None,
    ) -> uuid.UUID:
        embedder = get_embedder()
        emb = await embedder.embed_one(content)
        chunk = await self.repo.add(
            content, emb, kind=kind, agent_id=agent_id, run_id=run_id
        )
        await self.session.commit()
        return chunk.id
