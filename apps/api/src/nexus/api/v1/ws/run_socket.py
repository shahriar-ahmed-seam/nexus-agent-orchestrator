"""Per-run WebSocket: streams typed events from the EventBus to the client.

Token deltas are coalesced server-side over a short window to cap client
update rate and smooth the stream regardless of provider speed.
"""

from __future__ import annotations

import asyncio
import json
import uuid
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

from ....core.config import get_settings
from ....core.logging import get_logger
from ....events.bus import get_event_bus
from ....schemas.events import TokenDelta

router = APIRouter(tags=["ws"])
log = get_logger(__name__)


def _serialise(event: Any) -> str:
    if isinstance(event, BaseModel):
        return event.model_dump_json()
    return json.dumps(event, default=str)


@router.websocket("/ws/runs/{run_id}")
async def run_socket(websocket: WebSocket, run_id: uuid.UUID) -> None:
    settings = get_settings()
    await websocket.accept()
    bus = get_event_bus()

    coalesce_ms = max(0, settings.token_stream_coalesce_ms)
    coalesce_buffer: dict[str, list[str]] = {}
    last_flush = asyncio.get_event_loop().time()

    async def flush_tokens() -> None:
        nonlocal last_flush
        if not coalesce_buffer:
            return
        for node, parts in coalesce_buffer.items():
            payload = TokenDelta(run_id=run_id, node=node, text="".join(parts))
            await websocket.send_text(_serialise(payload))
        coalesce_buffer.clear()
        last_flush = asyncio.get_event_loop().time()

    try:
        async with bus.subscribe(run_id) as q:
            while True:
                try:
                    timeout = max(0.0, coalesce_ms / 1000.0) if coalesce_buffer else None
                    event = await asyncio.wait_for(q.get(), timeout=timeout)
                except asyncio.TimeoutError:
                    await flush_tokens()
                    continue

                if isinstance(event, TokenDelta):
                    coalesce_buffer.setdefault(event.node, []).append(event.text)
                    now = asyncio.get_event_loop().time()
                    if (now - last_flush) * 1000.0 >= coalesce_ms:
                        await flush_tokens()
                    continue

                # Non-token event: flush any pending tokens first to preserve order.
                await flush_tokens()
                await websocket.send_text(_serialise(event))
    except WebSocketDisconnect:
        return
    except Exception:  # pragma: no cover
        log.exception("ws.run_socket_failed", run_id=str(run_id))
        try:
            await websocket.close(code=1011)
        except Exception:
            pass
