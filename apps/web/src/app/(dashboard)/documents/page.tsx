"use client";

import * as React from "react";
import { Upload } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Badge, Input, Label } from "@/components/ui/form";
import { api } from "@/lib/api-client";
import { formatBytes, formatRelative } from "@/lib/format";
import type { DocumentRead } from "@/types/api";

export default function DocumentsPage() {
  const [docs, setDocs] = React.useState<DocumentRead[] | null>(null);
  const [error, setError] = React.useState<string | null>(null);
  const [busy, setBusy] = React.useState(false);
  const [title, setTitle] = React.useState("");

  const refresh = React.useCallback(async () => {
    try {
      setDocs(await api.documents.list());
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }, []);

  React.useEffect(() => {
    refresh();
  }, [refresh]);

  const onUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setBusy(true);
    setError(null);
    try {
      await api.documents.upload(file, title || file.name);
      setTitle("");
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
      e.target.value = "";
    }
  };

  return (
    <div className="h-full overflow-auto px-6 py-6">
      <div className="mx-auto max-w-4xl space-y-4">
        <h1 className="text-lg font-semibold">Documents</h1>

        <Card>
          <CardContent className="flex flex-col gap-3">
            <Label htmlFor="title">Title (optional)</Label>
            <Input
              id="title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Defaults to filename"
            />
            <div className="flex items-center gap-3">
              <label
                className="inline-flex h-9 cursor-pointer items-center gap-2 rounded-md bg-accent-strong px-4 text-sm font-medium text-white shadow-floating hover:bg-accent disabled:opacity-50"
                aria-disabled={busy}
              >
                <Upload className="h-4 w-4" />
                {busy ? "Uploading…" : "Upload PDF"}
                <input
                  type="file"
                  accept="application/pdf"
                  onChange={onUpload}
                  disabled={busy}
                  className="hidden"
                />
              </label>
              {error && <span className="text-xs text-err">{error}</span>}
            </div>
          </CardContent>
        </Card>

        <div className="space-y-3">
          {docs === null && !error && (
            <div className="text-sm text-fg-muted">Loading…</div>
          )}
          {docs?.length === 0 && (
            <div className="text-sm text-fg-muted">No documents.</div>
          )}
          {docs?.map((d) => (
            <Card key={d.id}>
              <CardContent>
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <div className="text-sm font-medium">{d.title}</div>
                    <div className="mt-1 text-xs text-fg-muted">
                      {formatBytes(d.size_bytes)} · {d.chunk_count} chunks ·{" "}
                      {formatRelative(d.created_at)}
                    </div>
                  </div>
                  <Badge tone="neutral">{d.mime_type}</Badge>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
}
