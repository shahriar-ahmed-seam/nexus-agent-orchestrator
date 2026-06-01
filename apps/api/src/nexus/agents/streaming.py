"""Bridge between LangGraph streaming and the in-process EventBus.

`run_graph_streaming` invokes the compiled graph, transforms LangGraph's
`astream_events` into our typed `RunStreamEvent` payloads, and publishes them
to the bus where the WebSocket layer fans them out.
"""

from __future__ import annotations

import uuid
from typing import Any

from ..core.logging import get_logger
from ..events.bus import EventBus
from ..schemas.events import (
    EdgeTraversed,
    NodeStatusEvent,
    RunCompleted,
    RunFailed,
    RunStarted,
    TokenDelta,
)

log = get_logger(__name__)


async def run_graph_streaming(
    *,
    graph: Any,
    run_id: uuid.UUID,
    objective: str,
    graph_name: str,
    bus: EventBus,
    config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Execute `graph` and stream events. Returns the final state dict."""
    await bus.publish(
        run_id, RunStarted(run_id=run_id, objective=objective, graph_name=graph_name)
    )

    final_state: dict[str, Any] = {}
    last_node: str | None = None

    try:
        async for event in graph.astream_events(
            {"objective": objective, "messages": [], "iterations": 0},
            config=config or {},
            version="v2",
        ):
            kind = event.get("event")
            name = event.get("name") or ""

            if kind == "on_chain_start" and name in {
                "planner",
                "researcher",
                "coder",
                "critic",
            }:
                if last_node and last_node != name:
                    await bus.publish(
                        run_id,
                        EdgeTraversed(run_id=run_id, from_node=last_node, to_node=name),
                    )
                last_node = name
                await bus.publish(
                    run_id, NodeStatusEvent(run_id=run_id, node=name, status="running")
                )

            elif kind == "on_chat_model_stream":
                chunk = event.get("data", {}).get("chunk")
                text = getattr(chunk, "content", None) or ""
                if text and last_node:
                    await bus.publish(
                        run_id, TokenDelta(run_id=run_id, node=last_node, text=text)
                    )

            elif kind == "on_chain_end" and name in {
                "planner",
                "researcher",
                "coder",
                "critic",
            }:
                await bus.publish(
                    run_id, NodeStatusEvent(run_id=run_id, node=name, status="completed")
                )
                output = event.get("data", {}).get("output")
                if isinstance(output, dict):
                    final_state.update(output)

    except Exception as exc:
        log.exception("graph.run_failed", run_id=str(run_id))
        await bus.publish(run_id, RunFailed(run_id=run_id, error=str(exc)))
        raise

    await bus.publish(run_id, RunCompleted(run_id=run_id, result=final_state or None))
    return final_state
