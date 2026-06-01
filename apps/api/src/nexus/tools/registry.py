"""Tool registry."""

from __future__ import annotations

from .base import Tool
from .calculator import CalculatorTool
from .google_search import GoogleSearchTool


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool | None:
        return self._tools.get(name)

    def names(self) -> list[str]:
        return sorted(self._tools.keys())

    def specs(self) -> list[dict]:
        return [t.spec() for t in self._tools.values()]

    def all(self) -> list[Tool]:
        return list(self._tools.values())


_default: ToolRegistry | None = None


def get_default_registry() -> ToolRegistry:
    global _default
    if _default is None:
        r = ToolRegistry()
        r.register(CalculatorTool())
        r.register(GoogleSearchTool())
        _default = r
    return _default
