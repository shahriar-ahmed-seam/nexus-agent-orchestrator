"""Document service — PDF upload + listing + RAG search."""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from ..core.exceptions import NotFoundError
from ..rag.embedder import get_embedder
from ..rag.ingest import PdfIngestor
from ..rag.retriever import Retriever
from ..repositories.document_repo import DocumentRepository
from ..schemas.document import DocumentRead


class DocumentService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = DocumentRepository(session)

    async def upload_pdf(self, *, title: str, source: str | None, data: bytes) -> DocumentRead:
        embedder = get_embedder()
        ingestor = PdfIngestor(self.repo, embedder)
        doc = await ingestor.ingest(title=title, source=source, data=data)
        await self.session.commit()
        await self.session.refresh(doc)
        return DocumentRead.model_validate(doc)

    async def list(self, *, limit: int = 50, offset: int = 0) -> list[DocumentRead]:
        docs = await self.repo.list(limit=limit, offset=offset)
        return [DocumentRead.model_validate(d) for d in docs]

    async def get(self, doc_id: uuid.UUID) -> DocumentRead:
        doc = await self.repo.get(doc_id)
        if doc is None:
            raise NotFoundError(f"document {doc_id} not found")
        return DocumentRead.model_validate(doc)

    async def search(self, query: str, *, limit: int = 5) -> list[dict]:
        retriever = Retriever(self.repo, get_embedder())
        return await retriever.search(query, limit=limit)
