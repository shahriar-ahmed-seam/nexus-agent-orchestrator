// API DTOs mirroring apps/api Pydantic schemas. These will be replaced by an
// OpenAPI-generated artifact once the API is reachable in CI.

export type RunStatus =
  | "pending"
  | "running"
  | "completed"
  | "failed"
  | "cancelled";

export type NodeStatus =
  | "idle"
  | "running"
  | "streaming"
  | "completed"
  | "failed";

export interface AgentRead {
  id: string;
  name: string;
  description: string | null;
  role: string;
  system_prompt: string;
  model: string;
  temperature: number;
  tools: string[];
  config: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface RunNodeStateRead {
  id: string;
  node_name: string;
  status: NodeStatus;
  output: string | null;
  tokens: number;
  extra: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface RunRead {
  id: string;
  objective: string;
  status: RunStatus;
  graph_name: string;
  result: Record<string, unknown> | null;
  error: string | null;
  nodes: RunNodeStateRead[];
  created_at: string;
  updated_at: string;
}

export interface DocumentRead {
  id: string;
  title: string;
  source: string | null;
  mime_type: string;
  size_bytes: number;
  char_count: number;
  chunk_count: number;
  created_at: string;
  updated_at: string;
}

export interface RunCreate {
  objective: string;
  graph_name?: string;
  config?: Record<string, unknown>;
}

export interface HealthRead {
  status: string;
  env: string;
  version: string;
  db: string;
  llm: string;
}
