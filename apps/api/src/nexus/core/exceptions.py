"""Domain exception hierarchy.

These are raised by services / repositories and mapped to HTTP responses by a
FastAPI exception handler registered in `main.py`.
"""

from __future__ import annotations


class NexusError(Exception):
    """Base for all domain errors."""

    status_code: int = 500
    code: str = "internal_error"

    def __init__(self, message: str, *, detail: dict | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.detail = detail or {}


class NotFoundError(NexusError):
    status_code = 404
    code = "not_found"


class ValidationError(NexusError):
    status_code = 422
    code = "validation_error"


class ConflictError(NexusError):
    status_code = 409
    code = "conflict"


class ToolError(NexusError):
    status_code = 500
    code = "tool_error"


class AgentError(NexusError):
    status_code = 500
    code = "agent_error"
