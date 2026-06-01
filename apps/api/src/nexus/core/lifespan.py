"""FastAPI lifespan: initialise + dispose the SQL engine."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from ..db.session import dispose_engine, init_engine
from .logging import configure_logging, get_logger


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    log = get_logger(__name__)
    init_engine()
    log.info("api.startup")
    try:
        yield
    finally:
        await dispose_engine()
        log.info("api.shutdown")
