"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity,
  Bot,
  FileText,
  GitBranch,
  Network,
  Wrench,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useUiStore } from "@/stores/ui-store";

const NAV = [
  { href: "/", label: "Overview", icon: Activity },
  { href: "/runs", label: "Runs", icon: GitBranch },
  { href: "/agents", label: "Agents", icon: Bot },
  { href: "/documents", label: "Documents", icon: FileText },
  { href: "/tools", label: "Tools", icon: Wrench },
] as const;

export function Sidebar() {
  const pathname = usePathname();
  const sidebarOpen = useUiStore((s) => s.sidebarOpen);

  return (
    <div className="flex h-full flex-col">
      <div
        className={cn(
          "flex h-14 items-center gap-2 border-b border-border px-4",
          !sidebarOpen && "justify-center px-0"
        )}
      >
        <div className="flex h-7 w-7 items-center justify-center rounded-md bg-accent-strong">
          <Network className="h-4 w-4 text-white" aria-hidden />
        </div>
        {sidebarOpen && (
          <div className="text-sm font-semibold tracking-tight">Nexus</div>
        )}
      </div>

      <nav className="flex-1 px-2 py-3">
        <ul className="space-y-1">
          {NAV.map(({ href, label, icon: Icon }) => {
            const active =
              href === "/" ? pathname === "/" : pathname?.startsWith(href);
            return (
              <li key={href}>
                <Link
                  href={href}
                  className={cn(
                    "flex h-9 items-center gap-3 rounded-md px-3 text-sm transition-colors",
                    active
                      ? "bg-accent/10 text-accent"
                      : "text-fg-muted hover:bg-bg-panel hover:text-fg"
                  )}
                >
                  <Icon className="h-4 w-4 shrink-0" aria-hidden />
                  {sidebarOpen && <span className="truncate">{label}</span>}
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
    </div>
  );
}
