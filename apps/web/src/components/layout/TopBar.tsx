"use client";

import * as React from "react";
import { PanelLeft, PanelRight, RadioTower } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/form";
import { useUiStore } from "@/stores/ui-store";
import { useRunStream } from "@/hooks/useRunStream";

interface TopBarProps {
  title?: string;
  actions?: React.ReactNode;
}

export function TopBar({ title, actions }: TopBarProps) {
  const toggleSidebar = useUiStore((s) => s.toggleSidebar);
  const toggleDetail = useUiStore((s) => s.toggleDetailPanel);
  const run = useRunStream();

  const tone =
    run.status === "running" || run.status === "streaming"
      ? "accent"
      : run.status === "completed"
        ? "ok"
        : run.status === "failed"
          ? "err"
          : "neutral";

  return (
    <div className="flex w-full items-center gap-3">
      <Button
        variant="ghost"
        size="icon"
        aria-label="Toggle sidebar"
        onClick={toggleSidebar}
      >
        <PanelLeft className="h-4 w-4" />
      </Button>
      <div className="text-sm font-medium tracking-tight text-fg">
        {title ?? "Nexus Agent Orchestrator"}
      </div>
      <Badge tone={tone} className="ml-2">
        <RadioTower className="h-3 w-3" aria-hidden />
        <span>{run.status}</span>
      </Badge>
      <div className="flex-1" />
      {actions}
      <Button
        variant="ghost"
        size="icon"
        aria-label="Toggle detail panel"
        onClick={toggleDetail}
      >
        <PanelRight className="h-4 w-4" />
      </Button>
    </div>
  );
}
