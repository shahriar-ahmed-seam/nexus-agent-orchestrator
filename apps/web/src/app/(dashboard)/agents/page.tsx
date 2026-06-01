"use client";

import * as React from "react";
import { Card, CardContent, CardDescription, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/form";
import { api } from "@/lib/api-client";
import type { AgentRead } from "@/types/api";

export default function AgentsPage() {
  const [agents, setAgents] = React.useState<AgentRead[] | null>(null);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    let cancelled = false;
    api.agents
      .list()
      .then((data) => !cancelled && setAgents(data))
      .catch((e) => !cancelled && setError(e instanceof Error ? e.message : String(e)));
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="h-full overflow-auto px-6 py-6">
      <div className="mx-auto max-w-4xl space-y-3">
        <h1 className="text-lg font-semibold">Agents</h1>
        {error && (
          <div className="rounded-md border border-err/40 bg-err/10 px-3 py-2 text-sm text-err">
            {error}
          </div>
        )}
        {agents === null && !error && (
          <div className="text-sm text-fg-muted">Loading…</div>
        )}
        {agents?.length === 0 && (
          <div className="text-sm text-fg-muted">
            No agents defined. Create one via{" "}
            <code className="font-mono text-xs">POST /api/v1/agents</code>.
          </div>
        )}
        {agents?.map((a) => (
          <Card key={a.id}>
            <CardContent>
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <CardTitle>{a.name}</CardTitle>
                  <CardDescription>
                    {a.description ?? "—"} · model {a.model} · temp {a.temperature}
                  </CardDescription>
                  <div className="mt-2 flex flex-wrap gap-1">
                    {a.tools.map((t) => (
                      <Badge key={t} tone="accent">
                        {t}
                      </Badge>
                    ))}
                  </div>
                </div>
                <Badge tone="neutral">{a.role}</Badge>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
