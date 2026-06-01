import type {
  AgentRead,
  DocumentRead,
  HealthRead,
  RunCreate,
  RunRead,
} from "@/types/api";

const BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

async function http<T>(
  path: string,
  init: RequestInit & { json?: unknown } = {}
): Promise<T> {
  const headers = new Headers(init.headers);
  let body = init.body;
  if (init.json !== undefined) {
    headers.set("content-type", "application/json");
    body = JSON.stringify(init.json);
  }
  const res = await fetch(`${BASE}${path}`, { ...init, headers, body });
  if (!res.ok) {
    let detail: unknown = undefined;
    try {
      detail = await res.json();
    } catch {
      /* ignore */
    }
    throw new Error(
      `HTTP ${res.status} ${res.statusText} ${path} :: ${JSON.stringify(detail)}`
    );
  }
  if (res.status === 204) return undefined as T;
  return (await res.json()) as T;
}

export const api = {
  health: () => http<HealthRead>("/api/v1/health"),
  agents: {
    list: () => http<AgentRead[]>("/api/v1/agents"),
    get: (id: string) => http<AgentRead>(`/api/v1/agents/${id}`),
  },
  runs: {
    list: () => http<RunRead[]>("/api/v1/runs"),
    get: (id: string) => http<RunRead>(`/api/v1/runs/${id}`),
    create: (payload: RunCreate) =>
      http<RunRead>("/api/v1/runs", { method: "POST", json: payload }),
  },
  documents: {
    list: () => http<DocumentRead[]>("/api/v1/documents"),
    upload: async (file: File, title: string, source?: string) => {
      const fd = new FormData();
      fd.append("title", title);
      if (source) fd.append("source", source);
      fd.append("file", file);
      const res = await fetch(`${BASE}/api/v1/documents`, {
        method: "POST",
        body: fd,
      });
      if (!res.ok) throw new Error(`upload failed: ${res.status}`);
      return (await res.json()) as DocumentRead;
    },
    search: (q: string, limit = 5) =>
      http<
        Array<{
          chunk_id: string;
          document_id: string;
          chunk_index: number;
          content: string;
          score: number;
        }>
      >(`/api/v1/documents/search/?q=${encodeURIComponent(q)}&limit=${limit}`),
  },
  tools: {
    list: () => http<Array<Record<string, unknown>>>("/api/v1/tools"),
  },
};

export const WS_BASE =
  process.env.NEXT_PUBLIC_WS_BASE_URL ?? "ws://localhost:8000";
