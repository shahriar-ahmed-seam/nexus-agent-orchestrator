"use client";

import { useCallback, useMemo, useSyncExternalStore } from "react";
import {
  nodeStateRegistry,
  type NodeSnapshot,
} from "@/streams/nodeStateRegistry";

/**
 * Subscribe to a single node's high-frequency state. Re-renders only when
 * THAT node's snapshot changes — siblings, the graph wrapper, and the page
 * shell are unaffected.
 */
export function useNodeStream(nodeId: string): NodeSnapshot {
  const fallback = useMemo<NodeSnapshot>(
    () =>
      Object.freeze({
        nodeId,
        status: "idle",
        tokens: "",
        updatedAt: 0,
        version: 0,
      }),
    [nodeId]
  );
  const subscribe = useCallback(
    (listener: () => void) => nodeStateRegistry.subscribe(nodeId, listener),
    [nodeId]
  );
  const getSnapshot = useCallback(
    () => nodeStateRegistry.get(nodeId) ?? fallback,
    [nodeId, fallback]
  );
  return useSyncExternalStore(subscribe, getSnapshot, getSnapshot);
}
