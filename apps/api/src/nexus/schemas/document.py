"""Document / RAG / memory DTOs."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    source: str | None
    mime_type: str
    size_bytes: int
    char_count: int
    chunk_count: int
    created_at: datetime
    updated_at: datetime


class DocumentChunkRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    document_id: uuid.UUID
    chunk_index: int
    content: str
    token_count: int


class MemorySearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    limit: int = Field(default=5, ge=1, le=50)
    agent_id: uuid.UUID | None = None


class MemorySearchHit(BaseModel):
    id: uuid.UUID
    content: str
    kind: str
    score: float = Field(description="Cosine similarity in [0,1]; 1.0 = identical")
    agent_id: uuid.UUID | None = None
    run_id: uuid.UUID | None = None
