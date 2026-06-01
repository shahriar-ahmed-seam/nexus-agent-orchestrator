"""Aggregates all v1 routes + WS endpoints under /api/v1."""

from __future__ import annotations

from fastapi import APIRouter

from .routes import agents, documents, health, memory, runs, tools
from .ws import run_socket

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(agents.router)
api_router.include_router(runs.router)
api_router.include_router(documents.router)
api_router.include_router(memory.router)
api_router.include_router(tools.router)
api_router.include_router(run_socket.router)
