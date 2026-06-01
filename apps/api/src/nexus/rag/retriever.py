"""Retriever — thin wrapper over the document repo + embedder."""

from __future__ import annotations

from ..repositories.document_repo import DocumentRepository
from .embedder import Embedder


class Retriever:
    def __init__(self, repo: DocumentRepository, embedder: Embedder) -> None:
        self.repo = repo
        self.embedder = embedder

    async def search(self, query: str, *, limit: int = 5) -> list[dict]:
        emb = await self.embedder.embed_one(query)
        hits = await self.repo.search(emb, limit=limit)
        return [
            {
                "chunk_id": str(chunk.id),
                "document_id": str(chunk.document_id),
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
                "score": score,
            }
            for chunk, score in hits
        ]
