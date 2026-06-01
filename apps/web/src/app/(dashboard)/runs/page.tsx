"use client";

import * as React from "react";
import Link from "next/link";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/form";
import { api } from "@/lib/api-client";
import { formatRelative, shortId } from "@/lib/format";
import type { RunRead } from "@/types/api";

export default function RunsPage() {
  const [runs, setRuns] = React.useState<RunRead[] | null>(null);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    let cancelled = false;
    api.runs
      .list()
      .then((data) => !cancelled && setRuns(data))
      .catch((e) => !cancelled && setError(e instanceof Error ? e.message : String(e)));
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="h-full overflow-auto px-6 py-6">
      <div className="mx-auto max-w-4xl space-y-3">
        <h1 className="text-lg font-semibold">Runs</h1>
        {error && (
          <div className="rounded-md border border-err/40 bg-err/10 px-3 py-2 text-sm text-err">
            {error}
          </div>
        )}
        {runs === null && !error && (
          <div className="text-sm text-fg-muted">Loading…</div>
        )}
        {runs?.length === 0 && (
          <div className="text-sm text-fg-muted">No runs yet.</div>
        )}
        {runs?.map((run) => (
          <Card key={run.id}>
            <CardContent>
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <Link
                    href={`/runs/${run.id}`}
                    className="text-sm font-medium hover:text-accent"
                  >
                    {run.objective}
                  </Link>
                  <div className="mt-1 text-xs text-fg-muted">
                    {shortId(run.id)} · {formatRelative(run.created_at)} ·{" "}
                    {run.graph_name}
                  </div>
                </div>
                <Badge
                  tone={
                    run.status === "completed"
                      ? "ok"
                      : run.status === "failed"
                        ? "err"
                        : run.status === "running"
                          ? "accent"
                          : "neutral"
                  }
                >
                  {run.status}
                </Badge>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
