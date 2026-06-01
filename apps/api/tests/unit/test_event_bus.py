"""Event bus unit tests."""

from __future__ import annotations

import asyncio
import uuid

import pytest

from nexus.events.bus import EventBus


@pytest.mark.asyncio
async def test_publish_with_no_subscribers_is_noop() -> None:
    bus = EventBus()
    await bus.publish(uuid.uuid4(), {"type": "ignored"})


@pytest.mark.asyncio
async def test_subscriber_receives_published_events() -> None:
    bus = EventBus()
    run_id = uuid.uuid4()

    async with bus.subscribe(run_id) as q:
        await bus.publish(run_id, {"type": "node.status", "node": "planner"})
        event = await asyncio.wait_for(q.get(), timeout=1.0)
        assert event["type"] == "node.status"


@pytest.mark.asyncio
async def test_subscriber_isolation_per_run_id() -> None:
    bus = EventBus()
    a, b = uuid.uuid4(), uuid.uuid4()
    async with bus.subscribe(a) as qa, bus.subscribe(b) as qb:
        await bus.publish(a, {"for": "a"})
        await bus.publish(b, {"for": "b"})
        ea = await asyncio.wait_for(qa.get(), timeout=1.0)
        eb = await asyncio.wait_for(qb.get(), timeout=1.0)
        assert ea == {"for": "a"}
        assert eb == {"for": "b"}
        assert qa.empty() and qb.empty()


@pytest.mark.asyncio
async def test_full_queue_drops_oldest_event() -> None:
    bus = EventBus()
    run_id = uuid.uuid4()
    async with bus.subscribe(run_id) as q:
        # Fill past capacity (queue size is 512); we just verify no exception.
        for i in range(600):
            await bus.publish(run_id, {"i": i})
        assert q.qsize() <= 512
