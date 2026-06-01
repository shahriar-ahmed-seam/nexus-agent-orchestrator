"""Run lifecycle: AgentRun + per-node state snapshots."""

from __future__ import annotations

import enum
import uuid
from datetime import datetime

from sqlalchemy import JSON, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import ENUM, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..base import Base, TimestampMixin


class RunStatus(str, enum.Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"
    cancelled = "cancelled"


class NodeStatus(str, enum.Enum):
    idle = "idle"
    running = "running"
    streaming = "streaming"
    completed = "completed"
    failed = "failed"


run_status_enum = ENUM(RunStatus, name="run_status", create_type=True)
node_status_enum = ENUM(NodeStatus, name="node_status", create_type=True)


class AgentRun(Base, TimestampMixin):
    __tablename__ = "agent_runs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[RunStatus] = mapped_column(
        run_status_enum, default=RunStatus.pending, nullable=False, index=True
    )
    graph_name: Mapped[str] = mapped_column(String(80), default="orchestrator", nullable=False)
    result: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime]
    updated_at: Mapped[datetime]

    nodes: Mapped[list["RunNodeState"]] = relationship(
        back_populates="run", cascade="all, delete-orphan", lazy="selectin"
    )


class RunNodeState(Base, TimestampMixin):
    __tablename__ = "run_node_states"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agent_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    node_name: Mapped[str] = mapped_column(String(80), nullable=False)
    status: Mapped[NodeStatus] = mapped_column(
        node_status_enum, default=NodeStatus.idle, nullable=False
    )
    output: Mapped[str | None] = mapped_column(Text, nullable=True)
    tokens: Mapped[int] = mapped_column(default=0, nullable=False)
    extra: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    created_at: Mapped[datetime]
    updated_at: Mapped[datetime]

    run: Mapped[AgentRun] = relationship(back_populates="nodes")
