"""WebSocket event envelopes streamed to the frontend.

Discriminated by `type` so the client dispatches without introspection.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class _BaseEvent(BaseModel):
    run_id: uuid.UUID
    ts: datetime = Field(default_factory=lambda: datetime.utcnow())


class RunStarted(_BaseEvent):
    type: Literal["run.started"] = "run.started"
    objective: str
    graph_name: str


class NodeStatusEvent(_BaseEvent):
    type: Literal["node.status"] = "node.status"
    node: str
    status: Literal["idle", "running", "streaming", "completed", "failed"]


class TokenDelta(_BaseEvent):
    type: Literal["token.delta"] = "token.delta"
    node: str
    text: str


class ToolCall(_BaseEvent):
    type: Literal["tool.call"] = "tool.call"
    node: str
    tool: str
    input: dict[str, Any]


class ToolResult(_BaseEvent):
    type: Literal["tool.result"] = "tool.result"
    node: str
    tool: str
    output: Any


class EdgeTraversed(_BaseEvent):
    type: Literal["edge.traversed"] = "edge.traversed"
    from_node: str
    to_node: str


class RunCompleted(_BaseEvent):
    type: Literal["run.completed"] = "run.completed"
    result: dict[str, Any] | None = None


class RunFailed(_BaseEvent):
    type: Literal["run.failed"] = "run.failed"
    error: str


RunStreamEvent = (
    RunStarted
    | NodeStatusEvent
    | TokenDelta
    | ToolCall
    | ToolResult
    | EdgeTraversed
    | RunCompleted
    | RunFailed
)
