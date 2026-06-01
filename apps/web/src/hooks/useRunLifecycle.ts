"use client";

import { useEffect } from "react";
import { connectRunStream, disconnectRunStream } from "@/streams/ws-client";

/**
 * Lifecycle hook: connects the run's WebSocket on mount and tears it down on
 * unmount or when `runId` changes. Components only need to call this once
 * per page that follows a run.
 */
export function useRunLifecycle(runId: string | null): void {
  useEffect(() => {
    if (!runId) return;
    connectRunStream(runId);
    return () => disconnectRunStream();
  }, [runId]);
}
