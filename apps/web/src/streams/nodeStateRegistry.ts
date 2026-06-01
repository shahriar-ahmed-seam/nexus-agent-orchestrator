// External mutable registry for high-frequency per-node state.
//
// React components subscribe to a SPECIFIC node-id via useSyncExternalStore;
// a token arriving for one node never re-renders any other component. This is
// the architectural wall between hot streams and the React render graph.

import type { NodeStatus } from "@/types/api";

export interface NodeSnapshot {
  nodeId: string;
  status: NodeStatus;
  tokens: string;       // accumulated text
  lastTool?: { name: string; input: unknown; output?: unknown };
  updatedAt: number;
  version: number;       // bumped per mutation; powers cheap memoisation
}

type Listener = () => void;

const _state = new Map<string, NodeSnapshot>();
const _listeners = new Map<string, Set<Listener>>();
let _globalVersion = 0;

function notify(nodeId: string): void {
  const set = _listeners.get(nodeId);
  if (!set) return;
  for (const l of set) l();
}

export const nodeStateRegistry = {
  get(nodeId: string): NodeSnapshot | undefined {
    return _state.get(nodeId);
  },

  ensure(nodeId: string): NodeSnapshot {
    let snap = _state.get(nodeId);
    if (!snap) {
      snap = {
        nodeId,
        status: "idle",
        tokens: "",
        updatedAt: Date.now(),
        version: ++_globalVersion,
      };
      _state.set(nodeId, snap);
    }
    return snap;
  },

  setStatus(nodeId: string, status: NodeStatus): void {
    const cur = this.ensure(nodeId);
    if (cur.status === status) return;
    _state.set(nodeId, {
      ...cur,
      status,
      updatedAt: Date.now(),
      version: ++_globalVersion,
    });
    notify(nodeId);
  },

  appendTokens(nodeId: string, text: string): void {
    if (!text) return;
    const cur = this.ensure(nodeId);
    _state.set(nodeId, {
      ...cur,
      tokens: cur.tokens + text,
      status: cur.status === "completed" ? cur.status : "streaming",
      updatedAt: Date.now(),
      version: ++_globalVersion,
    });
    notify(nodeId);
  },

  setTool(
    nodeId: string,
    tool: { name: string; input: unknown; output?: unknown }
  ): void {
    const cur = this.ensure(nodeId);
    _state.set(nodeId, {
      ...cur,
      lastTool: tool,
      updatedAt: Date.now(),
      version: ++_globalVersion,
    });
    notify(nodeId);
  },

  reset(nodeId: string): void {
    _state.delete(nodeId);
    notify(nodeId);
  },

  resetAll(): void {
    const ids = [..._state.keys()];
    _state.clear();
    for (const id of ids) notify(id);
  },

  subscribe(nodeId: string, listener: Listener): () => void {
    let set = _listeners.get(nodeId);
    if (!set) {
      set = new Set();
      _listeners.set(nodeId, set);
    }
    set.add(listener);
    return () => {
      set!.delete(listener);
      if (set!.size === 0) _listeners.delete(nodeId);
    };
  },
};
