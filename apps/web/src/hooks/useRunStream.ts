"use client";

import { useSyncExternalStore } from "react";
import { streamBus, type RunStreamSnapshot } from "@/streams/streamBus";

/**
 * Run-level state (status, active node, edge pings). Re-renders only on
 * lifecycle transitions — token deltas live in `useNodeStream` per node.
 */
export function useRunStream(): RunStreamSnapshot {
  return useSyncExternalStore(
    streamBus.subscribe,
    streamBus.getSnapshot,
    streamBus.getSnapshot
  );
}
