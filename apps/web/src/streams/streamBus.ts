// Run-level high-frequency state (separate registry from per-node so that
// run-level subscribers don't re-render on every token).

import type { RunStatus } from "@/types/api";

export interface RunStreamSnapshot {
  runId: string | null;
  status: RunStatus | "disconnected" | "connecting";
  activeNode: string | null;
  edgePings: Array<{ from: string; to: string; at: number }>;
  error: string | null;
  version: number;
}

type Listener = () => void;

let _snap: RunStreamSnapshot = {
  runId: null,
  status: "disconnected",
  activeNode: null,
  edgePings: [],
  error: null,
  version: 0,
};

const _listeners = new Set<Listener>();

function notify(): void {
  for (const l of _listeners) l();
}

function set(next: Partial<RunStreamSnapshot>): void {
  _snap = { ..._snap, ...next, version: _snap.version + 1 };
  notify();
}

export const streamBus = {
  getSnapshot(): RunStreamSnapshot {
    return _snap;
  },

  subscribe(listener: Listener): () => void {
    _listeners.add(listener);
    return () => {
      _listeners.delete(listener);
    };
  },

  setRun(runId: string): void {
    set({ runId, status: "connecting", activeNode: null, edgePings: [], error: null });
  },

  setStatus(status: RunStreamSnapshot["status"]): void {
    set({ status });
  },

  setActiveNode(node: string): void {
    set({ activeNode: node });
  },

  pushEdgePing(from: string, to: string): void {
    const at = Date.now();
    const pings = [..._snap.edgePings, { from, to, at }].slice(-32);
    set({ edgePings: pings });
  },

  setError(error: string): void {
    set({ status: "failed", error });
  },

  reset(): void {
    _snap = {
      runId: null,
      status: "disconnected",
      activeNode: null,
      edgePings: [],
      error: null,
      version: _snap.version + 1,
    };
    notify();
  },
};
