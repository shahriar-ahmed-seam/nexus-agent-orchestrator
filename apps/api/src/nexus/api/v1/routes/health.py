"""Health check."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from ....__init__ import __version__
from ....core.config import get_settings
from ....schemas.common import HealthRead
from ...deps import get_db

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthRead)
async def health(session: AsyncSession = Depends(get_db)) -> HealthRead:
    settings = get_settings()
    db_status = "ok"
    try:
        await session.execute(text("SELECT 1"))
    except Exception:
        db_status = "down"
    return HealthRead(
        env=settings.env,
        version=__version__,
        db=db_status,
        llm="openai" if settings.has_openai else "fake",
    )
