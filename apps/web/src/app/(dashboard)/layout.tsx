import * as React from "react";
import { AppShell } from "@/components/layout/AppShell";
import { Sidebar } from "@/components/layout/Sidebar";
import { TopBar } from "@/components/layout/TopBar";
import { RunDetailPanel } from "@/components/panels/RunDetailPanel";

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <AppShell
      sidebar={<Sidebar />}
      topbar={<TopBar />}
      detail={<RunDetailPanel />}
    >
      {children}
    </AppShell>
  );
}
