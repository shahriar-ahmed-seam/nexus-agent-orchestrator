// Discriminated event union streamed from /ws/runs/{run_id}.

export interface BaseEvent {
  run_id: string;
  ts: string;
}

export interface RunStartedEvent extends BaseEvent {
  type: "run.started";
  objective: string;
  graph_name: string;
}

export interface NodeStatusEvt extends BaseEvent {
  type: "node.status";
  node: string;
  status: "idle" | "running" | "streaming" | "completed" | "failed";
}

export interface TokenDeltaEvent extends BaseEvent {
  type: "token.delta";
  node: string;
  text: string;
}

export interface ToolCallEvent extends BaseEvent {
  type: "tool.call";
  node: string;
  tool: string;
  input: Record<string, unknown>;
}

export interface ToolResultEvent extends BaseEvent {
  type: "tool.result";
  node: string;
  tool: string;
  output: unknown;
}

export interface EdgeTraversedEvent extends BaseEvent {
  type: "edge.traversed";
  from_node: string;
  to_node: string;
}

export interface RunCompletedEvent extends BaseEvent {
  type: "run.completed";
  result: Record<string, unknown> | null;
}

export interface RunFailedEvent extends BaseEvent {
  type: "run.failed";
  error: string;
}

export type RunStreamEvent =
  | RunStartedEvent
  | NodeStatusEvt
  | TokenDeltaEvent
  | ToolCallEvent
  | ToolResultEvent
  | EdgeTraversedEvent
  | RunCompletedEvent
  | RunFailedEvent;
