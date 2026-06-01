"""Process-local event bus.

Producers (LangGraph streaming hook) call `publish(run_id, event)`.
Consumers (WebSocket handler) call `subscribe(run_id)` and iterate.

Each subscriber has its own bounded queue. If a slow consumer fills up, the
oldest event is dropped (`drop_oldest`) so a stuck client never stalls the
producer. This is appropriate for a streaming UI where the client can always
re-fetch authoritative state via REST.
"""

from __future__ import annotations

import asyncio
import uuid
from collections import defaultdict
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from ..core.logging import get_logger

log = get_logger(__name__)

_QUEUE_MAX = 512


class EventBus:
    def __init__(self) -> None:
        self._subs: dict[uuid.UUID, set[asyncio.Queue[Any]]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def publish(self, run_id: uuid.UUID, event: Any) -> None:
        async with self._lock:
            queues = list(self._subs.get(run_id, ()))
        for q in queues:
            if q.full():
                try:
                    q.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            try:
                q.put_nowait(event)
            except asyncio.QueueFull:
                log.warning("event_bus.drop", run_id=str(run_id))

    @asynccontextmanager
    async def subscribe(self, run_id: uuid.UUID) -> AsyncIterator[asyncio.Queue[Any]]:
        q: asyncio.Queue[Any] = asyncio.Queue(maxsize=_QUEUE_MAX)
        async with self._lock:
            self._subs[run_id].add(q)
        try:
            yield q
        finally:
            async with self._lock:
                self._subs[run_id].discard(q)
                if not self._subs[run_id]:
                    del self._subs[run_id]

    async def stream(self, run_id: uuid.UUID) -> AsyncIterator[Any]:
        async with self.subscribe(run_id) as q:
            while True:
                yield await q.get()


_bus: EventBus | None = None


def get_event_bus() -> EventBus:
    global _bus
    if _bus is None:
        _bus = EventBus()
    return _bus
