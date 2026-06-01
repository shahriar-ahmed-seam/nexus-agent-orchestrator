"use client";

import * as React from "react";
import { Card, CardContent, CardDescription, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api-client";

interface ToolSpec {
  type: string;
  function: {
    name: string;
    description: string;
    parameters: Record<string, unknown>;
  };
}

export default function ToolsPage() {
  const [tools, setTools] = React.useState<ToolSpec[] | null>(null);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    let cancelled = false;
    api.tools
      .list()
      .then((data) => !cancelled && setTools(data as unknown as ToolSpec[]))
      .catch((e) => !cancelled && setError(e instanceof Error ? e.message : String(e)));
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="h-full overflow-auto px-6 py-6">
      <div className="mx-auto max-w-4xl space-y-3">
        <h1 className="text-lg font-semibold">Registered tools</h1>
        {error && (
          <div className="rounded-md border border-err/40 bg-err/10 px-3 py-2 text-sm text-err">
            {error}
          </div>
        )}
        {tools === null && !error && <div className="text-sm text-fg-muted">Loading…</div>}
        {tools?.map((t) => (
          <Card key={t.function.name}>
            <CardContent>
              <CardTitle>{t.function.name}</CardTitle>
              <CardDescription>{t.function.description}</CardDescription>
              <pre className="mt-3 overflow-auto rounded bg-bg-base/70 p-3 font-mono text-[11px] text-fg-muted">
                {JSON.stringify(t.function.parameters, null, 2)}
              </pre>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
