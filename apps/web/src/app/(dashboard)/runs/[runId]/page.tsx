"use client";

import * as React from "react";
import { useParams } from "next/navigation";
import { AgentGraphCanvas } from "@/components/graph/AgentGraphCanvas";
import { useRunLifecycle } from "@/hooks/useRunLifecycle";
import { useSelectionStore } from "@/stores/selection-store";

export default function RunDetailPage() {
  const params = useParams<{ runId: string }>();
  const runId = params?.runId ?? null;

  const setSelectedRunId = useSelectionStore((s) => s.setSelectedRunId);
  React.useEffect(() => {
    setSelectedRunId(runId);
  }, [runId, setSelectedRunId]);

  useRunLifecycle(runId);

  return (
    <div className="h-full">
      <AgentGraphCanvas />
    </div>
  );
}
