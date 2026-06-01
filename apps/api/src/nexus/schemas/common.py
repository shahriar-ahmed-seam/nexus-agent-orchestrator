"""Cross-cutting schema fragments."""

from __future__ import annotations

from pydantic import BaseModel, Field


class HealthRead(BaseModel):
    status: str = "ok"
    env: str
    version: str
    db: str = Field(description="ok | degraded | down")
    llm: str = Field(description="openai | fake")


class PageMeta(BaseModel):
    total: int
    limit: int
    offset: int
