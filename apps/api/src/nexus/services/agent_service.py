"""Agent service — bridges schemas and the agent repository."""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from ..core.exceptions import ConflictError, NotFoundError
from ..db.models.agent import Agent
from ..repositories.agent_repo import AgentRepository
from ..schemas.agent import AgentCreate, AgentRead, AgentUpdate


class AgentService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = AgentRepository(session)

    async def create(self, payload: AgentCreate) -> AgentRead:
        if await self.repo.get_by_name(payload.name):
            raise ConflictError(f"agent with name {payload.name!r} already exists")
        agent = Agent(**payload.model_dump())
        await self.repo.create(agent)
        await self.session.commit()
        await self.session.refresh(agent)
        return AgentRead.model_validate(agent)

    async def get(self, agent_id: uuid.UUID) -> AgentRead:
        agent = await self.repo.get(agent_id)
        if agent is None:
            raise NotFoundError(f"agent {agent_id} not found")
        return AgentRead.model_validate(agent)

    async def list(self, *, limit: int = 50, offset: int = 0) -> list[AgentRead]:
        agents = await self.repo.list(limit=limit, offset=offset)
        return [AgentRead.model_validate(a) for a in agents]

    async def update(self, agent_id: uuid.UUID, payload: AgentUpdate) -> AgentRead:
        agent = await self.repo.get(agent_id)
        if agent is None:
            raise NotFoundError(f"agent {agent_id} not found")
        data = payload.model_dump(exclude_unset=True)
        for k, v in data.items():
            setattr(agent, k, v)
        await self.session.commit()
        await self.session.refresh(agent)
        return AgentRead.model_validate(agent)

    async def delete(self, agent_id: uuid.UUID) -> None:
        agent = await self.repo.get(agent_id)
        if agent is None:
            raise NotFoundError(f"agent {agent_id} not found")
        await self.repo.delete(agent)
        await self.session.commit()
