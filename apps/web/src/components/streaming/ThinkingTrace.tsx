"use client";

import * as React from "react";
import { useNodeStream } from "@/hooks/useNodeStream";
import { Badge } from "@/components/ui/form";
import { cn } from "@/lib/utils";

const NODES = ["planner", "researcher", "coder", "critic"] as const;

export function ThinkingTrace() {
  const [selected, setSelected] = React.useState<(typeof NODES)[number]>(
    "planner"
  );
  return (
    <div className="flex h-full flex-col">
      <div className="flex flex-wrap gap-1 border-b border-border px-3 py-2">
        {NODES.map((n) => (
          <button
            key={n}
            onClick={() => setSelected(n)}
            className={cn(
              "rounded-md border px-2 py-1 text-xs capitalize transition-colors",
              selected === n
                ? "border-accent text-accent bg-accent/10"
                : "border-border text-fg-muted hover:text-fg"
            )}
          >
            {n}
          </button>
        ))}
      </div>
      <NodeTrace nodeId={selected} />
    </div>
  );
}

function NodeTrace({ nodeId }: { nodeId: string }) {
  const snap = useNodeStream(nodeId);
  const text = React.useDeferredValue(snap.tokens);

  return (
    <div className="flex-1 overflow-hidden">
      <div className="flex items-center gap-2 px-3 py-2">
        <Badge tone={snap.status === "completed" ? "ok" : snap.status === "failed" ? "err" : snap.status === "idle" ? "neutral" : "accent"}>
          {snap.status}
        </Badge>
        <span className="text-xs text-fg-muted">
          {snap.tokens.length} chars · v{snap.version}
        </span>
      </div>
      <pre className="scrollbar-thin h-full overflow-auto whitespace-pre-wrap px-3 pb-3 font-mono text-[12px] leading-relaxed text-fg-muted">
        {text || "— waiting for tokens —"}
      </pre>
    </div>
  );
}
