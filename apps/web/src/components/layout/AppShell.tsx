"use client";

import * as React from "react";
import { cn } from "@/lib/utils";
import { useUiStore } from "@/stores/ui-store";

interface AppShellProps {
  sidebar: React.ReactNode;
  topbar: React.ReactNode;
  detail?: React.ReactNode;
  children: React.ReactNode;
}

/**
 * Three-column shell: sidebar (cold), topbar (cold), workspace (cold container
 * for hot children), optional detail panel (cold). Hot rendering happens
 * inside `children` via per-node islands.
 */
export function AppShell({
  sidebar,
  topbar,
  detail,
  children,
}: AppShellProps) {
  const sidebarOpen = useUiStore((s) => s.sidebarOpen);
  const detailOpen = useUiStore((s) => s.detailPanelOpen);

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-bg-base text-fg">
      <aside
        className={cn(
          "border-r border-border bg-bg-elev transition-[width] duration-200 ease-out",
          sidebarOpen ? "w-64" : "w-14"
        )}
        data-state={sidebarOpen ? "open" : "collapsed"}
      >
        {sidebar}
      </aside>
      <div className="flex flex-1 flex-col">
        <header className="flex h-14 items-center border-b border-border bg-bg-elev/70 px-4 backdrop-blur">
          {topbar}
        </header>
        <div className="flex flex-1 overflow-hidden">
          <main className="flex-1 overflow-hidden">{children}</main>
          {detail && (
            <aside
              className={cn(
                "border-l border-border bg-bg-elev transition-[width] duration-200 ease-out",
                detailOpen ? "w-96" : "w-0 border-l-0"
              )}
            >
              {detailOpen && detail}
            </aside>
          )}
        </div>
      </div>
    </div>
  );
}
