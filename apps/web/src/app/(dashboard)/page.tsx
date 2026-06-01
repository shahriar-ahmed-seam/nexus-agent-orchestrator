"use client";

import * as React from "react";
import { Play } from "lucide-react";
import { AgentGraphCanvas } from "@/components/graph/AgentGraphCanvas";
import { Button } from "@/components/ui/button";
import { Label, Textarea } from "@/components/ui/form";
import { api } from "@/lib/api-client";
import { useRunLifecycle } from "@/hooks/useRunLifecycle";
import { useSelectionStore } from "@/stores/selection-store";

export default function OverviewPage() {
  const [objective, setObjective] = React.useState(
    "Summarise the architectural trade-offs of vector vs keyword search."
  );
  const [busy, setBusy] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);

  const selectedRunId = useSelectionStore((s) => s.selectedRunId);
  const setSelectedRunId = useSelectionStore((s) => s.setSelectedRunId);

  useRunLifecycle(selectedRunId);

  const startRun = async () => {
    setBusy(true);
    setError(null);
    try {
      const run = await api.runs.create({ objective });
      setSelectedRunId(run.id);
    } catch (e) {
      setError(e instanceof Error ? e.message : "failed to start run");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="flex h-full flex-col">
      <section className="border-b border-border bg-bg-elev/40 px-6 py-4">
        <div className="mx-auto flex max-w-4xl flex-col gap-3">
          <Label htmlFor="objective">Objective</Label>
          <Textarea
            id="objective"
            value={objective}
            onChange={(e) => setObjective(e.target.value)}
            rows={3}
          />
          <div className="flex items-center justify-between gap-3">
            <div className="text-xs text-fg-muted">
              {selectedRunId ? `Following run ${selectedRunId.slice(0, 8)}` : "No active run."}
              {error && <span className="ml-3 text-err">{error}</span>}
            </div>
            <Button onClick={startRun} disabled={busy || objective.trim().length === 0}>
              <Play className="h-4 w-4" />
              {busy ? "Starting…" : "Start run"}
            </Button>
          </div>
        </div>
      </section>
      <section className="relative flex-1">
        <AgentGraphCanvas />
      </section>
    </div>
  );
}
