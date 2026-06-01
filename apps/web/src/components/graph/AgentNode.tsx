"use client";

import * as React from "react";
import { Handle, Position, type NodeProps } from "@xyflow/react";
import { CircleDot, CircleCheck, CircleX, Loader2 } from "lucide-react";
import { cn } from "@/lib/utils";
import { useNodeStream } from "@/hooks/useNodeStream";

export interface AgentNodeData extends Record<string, unknown> {
  label: string;
  role?: string;
}

const STATUS_STYLES = {
  idle: { ring: "border-border", icon: CircleDot, tone: "text-fg-muted" },
  running: {
    ring: "border-accent shadow-[0_0_0_2px_rgba(110,168,254,0.25)]",
    icon: Loader2,
    tone: "text-accent",
  },
  streaming: {
    ring: "border-accent shadow-[0_0_0_2px_rgba(110,168,254,0.35)]",
    icon: Loader2,
    tone: "text-accent",
  },
  completed: { ring: "border-ok/60", icon: CircleCheck, tone: "text-ok" },
  failed: { ring: "border-err/70", icon: CircleX, tone: "text-err" },
} as const;

function AgentNodeImpl({ id, data }: NodeProps) {
  const snap = useNodeStream(id);
  const styles = STATUS_STYLES[snap.status] ?? STATUS_STYLES.idle;
  const Icon = styles.icon;
  const animate = snap.status === "running" || snap.status === "streaming";
  const nodeData = data as AgentNodeData;

  return (
    <div
      className={cn(
        "min-w-[180px] rounded-lg border bg-bg-elev px-4 py-3 transition-shadow",
        styles.ring
      )}
      role="group"
      aria-label={`Agent node ${nodeData.label} status ${snap.status}`}
    >
      <Handle
        type="target"
        position={Position.Left}
        className="!bg-border !border-border"
      />
      <div className="flex items-center gap-2">
        <Icon
          className={cn("h-4 w-4 shrink-0", styles.tone, animate && "animate-spin")}
          aria-hidden
        />
        <div className="flex-1">
          <div className="text-sm font-semibold leading-tight">
            {nodeData.label}
          </div>
          {nodeData.role && (
            <div className="text-[11px] uppercase tracking-wide text-fg-dim">
              {nodeData.role}
            </div>
          )}
        </div>
      </div>
      {snap.tokens && (
        <div className="mt-2 max-h-20 overflow-hidden rounded bg-bg-base/70 px-2 py-1 font-mono text-[11px] leading-snug text-fg-muted">
          {snap.tokens.slice(-180)}
        </div>
      )}
      <Handle
        type="source"
        position={Position.Right}
        className="!bg-border !border-border"
      />
    </div>
  );
}

export const AgentNode = React.memo(AgentNodeImpl);
