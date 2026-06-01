"""Tool abstraction.

Tools are typed, async, side-effect-isolated callables. The LLM is given
their JSON schema and decides when to invoke. The ToolRegistry resolves names
to implementations at runtime.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class ToolResult:
    ok: bool
    output: Any
    error: str | None = None
    meta: dict[str, Any] = field(default_factory=dict)


class Tool(ABC):
    """Base class. Subclasses set `name`, `description`, `input_schema`."""

    name: str
    description: str
    input_schema: dict[str, Any]

    @abstractmethod
    async def run(self, **kwargs: Any) -> ToolResult: ...

    def spec(self) -> dict[str, Any]:
        """Return an OpenAI/Anthropic-compatible tool spec."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.input_schema,
            },
        }
