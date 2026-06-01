// WebSocket connection per run. Dispatches incoming events into the two
// external stores (nodeStateRegistry + streamBus). Components never see the
// socket directly — they consume the stores.

import { WS_BASE } from "@/lib/api-client";
import type { RunStreamEvent } from "@/types/events";
import { nodeStateRegistry } from "./nodeStateRegistry";
import { streamBus } from "./streamBus";

let _socket: WebSocket | null = null;
let _activeRunId: string | null = null;

function dispatch(evt: RunStreamEvent): void {
  switch (evt.type) {
    case "run.started":
      streamBus.setStatus("running");
      break;
    case "node.status":
      nodeStateRegistry.setStatus(evt.node, evt.status);
      if (evt.status === "running" || evt.status === "streaming") {
        streamBus.setActiveNode(evt.node);
      }
      break;
    case "token.delta":
      nodeStateRegistry.appendTokens(evt.node, evt.text);
      break;
    case "tool.call":
      nodeStateRegistry.setTool(evt.node, {
        name: evt.tool,
        input: evt.input,
      });
      break;
    case "tool.result":
      nodeStateRegistry.setTool(evt.node, {
        name: evt.tool,
        input: undefined,
        output: evt.output,
      });
      break;
    case "edge.traversed":
      streamBus.pushEdgePing(evt.from_node, evt.to_node);
      break;
    case "run.completed":
      streamBus.setStatus("completed");
      break;
    case "run.failed":
      streamBus.setError(evt.error);
      break;
  }
}

export function connectRunStream(runId: string): void {
  if (_socket && _activeRunId === runId) return;
  disconnectRunStream();

  nodeStateRegistry.resetAll();
  streamBus.setRun(runId);

  const url = `${WS_BASE}/api/v1/ws/runs/${runId}`;
  const ws = new WebSocket(url);
  _socket = ws;
  _activeRunId = runId;

  ws.onopen = () => {
    streamBus.setStatus("running");
  };
  ws.onmessage = (msg) => {
    try {
      const parsed = JSON.parse(msg.data) as RunStreamEvent;
      dispatch(parsed);
    } catch {
      // Malformed payloads are dropped silently — auth/errors are out-of-band.
    }
  };
  ws.onerror = () => {
    streamBus.setError("websocket error");
  };
  ws.onclose = () => {
    if (_activeRunId === runId) {
      const cur = streamBus.getSnapshot();
      if (cur.status === "running" || cur.status === "connecting") {
        streamBus.setStatus("disconnected");
      }
    }
  };
}

export function disconnectRunStream(): void {
  if (_socket) {
    try {
      _socket.close();
    } catch {
      /* ignore */
    }
  }
  _socket = null;
  _activeRunId = null;
}
