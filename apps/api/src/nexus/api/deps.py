"""FastAPI dependency providers."""

from __future__ import annotations

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_session_factory


async def get_db() -> AsyncIterator[AsyncSession]:
    """Per-request async session. Routes commit explicitly via service methods."""
    factory = get_session_factory()
    async with factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
