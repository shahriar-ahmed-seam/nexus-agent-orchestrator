"""PDF ingestion pipeline."""

from __future__ import annotations

import io

from pypdf import PdfReader

from ..db.models.document import Document, DocumentChunk
from ..repositories.document_repo import DocumentRepository
from .chunker import chunk_text
from .embedder import Embedder


def extract_pdf_text(data: bytes) -> str:
    reader = PdfReader(io.BytesIO(data))
    pages: list[str] = []
    for page in reader.pages:
        try:
            pages.append(page.extract_text() or "")
        except Exception:
            # Skip unreadable pages rather than failing the whole ingest.
            pages.append("")
    return "\n\n".join(p for p in pages if p)


class PdfIngestor:
    def __init__(self, repo: DocumentRepository, embedder: Embedder) -> None:
        self.repo = repo
        self.embedder = embedder

    async def ingest(
        self,
        *,
        title: str,
        source: str | None,
        data: bytes,
        max_tokens: int = 512,
        overlap: int = 64,
    ) -> Document:
        text = extract_pdf_text(data)
        chunks = chunk_text(text, max_tokens=max_tokens, overlap=overlap)

        doc = Document(
            title=title,
            source=source,
            mime_type="application/pdf",
            size_bytes=len(data),
            char_count=len(text),
            chunk_count=len(chunks),
        )
        await self.repo.create(doc)

        if chunks:
            embeddings = await self.embedder.embed([c.text for c in chunks])
            chunk_models = [
                DocumentChunk(
                    document_id=doc.id,
                    chunk_index=c.index,
                    content=c.text,
                    token_count=c.token_count,
                    embedding=emb,
                )
                for c, emb in zip(chunks, embeddings, strict=True)
            ]
            await self.repo.add_chunks(chunk_models)

        return doc
