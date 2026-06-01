"""Graph factory dispatcher."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from .orchestrator import build_orchestrator_graph

_BUILDERS: dict[str, Callable[..., Any]] = {
    "orchestrator": build_orchestrator_graph,
}


def build_graph(name: str, *, checkpointer: object | None = None) -> Any:
    builder = _BUILDERS.get(name)
    if builder is None:
        raise ValueError(f"unknown graph: {name!r}")
    return builder(checkpointer=checkpointer)


def known_graphs() -> list[str]:
    return sorted(_BUILDERS.keys())
