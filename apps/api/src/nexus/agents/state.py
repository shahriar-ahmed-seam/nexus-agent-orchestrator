"""Shared TypedDict state for the orchestrator graph."""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict


class OrchestratorState(TypedDict, total=False):
    objective: str
    plan: list[str]
    research: list[dict[str, Any]]
    code: str
    critique: str
    final: str
    messages: Annotated[list[dict[str, Any]], operator.add]
    iterations: int
