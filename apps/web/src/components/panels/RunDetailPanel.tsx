"use client";

import * as React from "react";
import { useRunStream } from "@/hooks/useRunStream";
import { Badge } from "@/components/ui/form";
import { ThinkingTrace } from "@/components/streaming/ThinkingTrace";
import { shortId } from "@/lib/format";

export function RunDetailPanel() {
  const run = useRunStream();
  return (
    <div className="flex h-full flex-col">
      <header className="border-b border-border px-4 py-3">
        <div className="flex items-center justify-between">
          <div className="text-sm font-semibold">Run detail</div>
          <Badge
            tone={
              run.status === "completed"
                ? "ok"
                : run.status === "failed"
                  ? "err"
                  : run.status === "running" || run.status === "streaming"
                    ? "accent"
                    : "neutral"
            }
          >
            {run.status}
          </Badge>
        </div>
        <div className="mt-1 text-xs text-fg-muted">
          run · {run.runId ? shortId(run.runId) : "—"}
        </div>
        {run.activeNode && (
          <div className="mt-1 text-xs text-fg-muted">
            active node · <span className="text-fg">{run.activeNode}</span>
          </div>
        )}
      </header>

      <section className="border-b border-border px-4 py-3">
        <div className="mb-2 text-xs font-medium uppercase tracking-wide text-fg-dim">
          Recent edge traversals
        </div>
        <ul className="space-y-1 text-xs">
          {run.edgePings.length === 0 && (
            <li className="text-fg-muted">No traversals yet.</li>
          )}
          {run.edgePings
            .slice(-5)
            .reverse()
            .map((p, i) => (
              <li key={`${p.from}-${p.to}-${p.at}-${i}`} className="font-mono">
                {p.from} → {p.to}
              </li>
            ))}
        </ul>
      </section>

      <section className="flex flex-1 flex-col">
        <div className="px-4 pt-3 text-xs font-medium uppercase tracking-wide text-fg-dim">
          Thinking trace
        </div>
        <div className="flex-1 overflow-hidden">
          <ThinkingTrace />
        </div>
      </section>

      {run.error && (
        <footer className="border-t border-border bg-err/10 px-4 py-3 text-xs text-err">
          {run.error}
        </footer>
      )}
    </div>
  );
}
