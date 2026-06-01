"use client";

import { useCallback, useSyncExternalStore } from "react";
import {
  nodeStateRegistry,
  type NodeSnapshot,
} from "@/streams/nodeStateRegistry";

const EMPTY_SNAPSHOT: NodeSnapshot = Object.freeze({
  nodeId: "",
  status: "idle",
  tokens: "",
  updatedAt: 0,
  version: 0,
});

/**
 * Subscribe to a single node's high-frequency state. Re-renders only when
 * THAT node's snapshot changes — siblings, the graph wrapper, and the page
 * shell are unaffected.
 */
export function useNodeStream(nodeId: string): NodeSnapshot {
  const subscribe = useCallback(
    (listener: () => void) => nodeStateRegistry.subscribe(nodeId, listener),
    [nodeId]
  );
  const getSnapshot = useCallback(
    () => nodeStateRegistry.get(nodeId) ?? { ...EMPTY_SNAPSHOT, nodeId },
    [nodeId]
  );
  return useSyncExternalStore(subscribe, getSnapshot, getSnapshot);
}
