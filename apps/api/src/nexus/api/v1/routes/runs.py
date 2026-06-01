"""Run lifecycle routes."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from ....schemas.run import RunCreate, RunRead
from ....services.run_service import RunService
from ...deps import get_db

router = APIRouter(prefix="/runs", tags=["runs"])


@router.post("", response_model=RunRead, status_code=status.HTTP_201_CREATED)
async def create_run(
    payload: RunCreate, session: AsyncSession = Depends(get_db)
) -> RunRead:
    return await RunService(session).create(payload)


@router.get("", response_model=list[RunRead])
async def list_runs(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db),
) -> list[RunRead]:
    return await RunService(session).list(limit=limit, offset=offset)


@router.get("/{run_id}", response_model=RunRead)
async def get_run(
    run_id: uuid.UUID, session: AsyncSession = Depends(get_db)
) -> RunRead:
    return await RunService(session).get(run_id)
