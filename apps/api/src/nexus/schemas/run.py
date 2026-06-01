"""Run DTOs."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from ..db.models.run import NodeStatus, RunStatus


class RunCreate(BaseModel):
    objective: str = Field(min_length=1, max_length=8000)
    graph_name: str = "orchestrator"
    config: dict[str, Any] = Field(default_factory=dict)


class RunNodeStateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    node_name: str
    status: NodeStatus
    output: str | None
    tokens: int
    extra: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class RunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    objective: str
    status: RunStatus
    graph_name: str
    result: dict[str, Any] | None
    error: str | None
    nodes: list[RunNodeStateRead] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
