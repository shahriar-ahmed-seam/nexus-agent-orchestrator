"""Tool catalog route."""

from __future__ import annotations

from fastapi import APIRouter

from ....tools.registry import get_default_registry

router = APIRouter(prefix="/tools", tags=["tools"])


@router.get("")
async def list_tools() -> list[dict]:
    return get_default_registry().specs()
