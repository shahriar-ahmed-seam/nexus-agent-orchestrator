"""Agent CRUD routes."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from ....schemas.agent import AgentCreate, AgentRead, AgentUpdate
from ....services.agent_service import AgentService
from ...deps import get_db

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("", response_model=AgentRead, status_code=status.HTTP_201_CREATED)
async def create_agent(
    payload: AgentCreate, session: AsyncSession = Depends(get_db)
) -> AgentRead:
    return await AgentService(session).create(payload)


@router.get("", response_model=list[AgentRead])
async def list_agents(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db),
) -> list[AgentRead]:
    return await AgentService(session).list(limit=limit, offset=offset)


@router.get("/{agent_id}", response_model=AgentRead)
async def get_agent(
    agent_id: uuid.UUID, session: AsyncSession = Depends(get_db)
) -> AgentRead:
    return await AgentService(session).get(agent_id)


@router.patch("/{agent_id}", response_model=AgentRead)
async def update_agent(
    agent_id: uuid.UUID,
    payload: AgentUpdate,
    session: AsyncSession = Depends(get_db),
) -> AgentRead:
    return await AgentService(session).update(agent_id, payload)


@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(
    agent_id: uuid.UUID, session: AsyncSession = Depends(get_db)
) -> None:
    await AgentService(session).delete(agent_id)
