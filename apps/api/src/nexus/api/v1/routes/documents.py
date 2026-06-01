"""Document upload + listing + RAG search routes."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from ....core.exceptions import ValidationError
from ....schemas.document import DocumentRead
from ....services.document_service import DocumentService
from ...deps import get_db

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
async def upload_document(
    title: str = Form(...),
    source: str | None = Form(default=None),
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_db),
) -> DocumentRead:
    if file.content_type not in {"application/pdf", "application/octet-stream"}:
        raise ValidationError(f"unsupported content type: {file.content_type}")
    data = await file.read()
    if not data:
        raise ValidationError("empty upload")
    return await DocumentService(session).upload_pdf(title=title, source=source, data=data)


@router.get("", response_model=list[DocumentRead])
async def list_documents(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db),
) -> list[DocumentRead]:
    return await DocumentService(session).list(limit=limit, offset=offset)


@router.get("/{doc_id}", response_model=DocumentRead)
async def get_document(
    doc_id: uuid.UUID, session: AsyncSession = Depends(get_db)
) -> DocumentRead:
    return await DocumentService(session).get(doc_id)


@router.get("/search/")
async def search_documents(
    q: str = Query(min_length=1, max_length=2000),
    limit: int = Query(default=5, ge=1, le=50),
    session: AsyncSession = Depends(get_db),
) -> list[dict]:
    return await DocumentService(session).search(q, limit=limit)
