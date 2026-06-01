"""Memory search routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ....schemas.document import MemorySearchHit, MemorySearchRequest
from ....services.memory_service import MemoryService
from ...deps import get_db

router = APIRouter(prefix="/memory", tags=["memory"])


@router.post("/search", response_model=list[MemorySearchHit])
async def search_memory(
    payload: MemorySearchRequest, session: AsyncSession = Depends(get_db)
) -> list[MemorySearchHit]:
    return await MemoryService(session).search(payload)
