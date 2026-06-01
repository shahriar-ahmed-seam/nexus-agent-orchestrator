"use client";

import * as React from "react";
import {
  Background,
  Controls,
  MiniMap,
  ReactFlow,
  ReactFlowProvider,
  type Edge,
  type Node,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";

import { AgentNode } from "./AgentNode";

const NODE_TYPES = { agent: AgentNode } as const;

const NODES: Node[] = [
  {
    id: "planner",
    type: "agent",
    position: { x: 0, y: 80 },
    data: { label: "Planner", role: "decompose" },
  },
  {
    id: "researcher",
    type: "agent",
    position: { x: 280, y: 80 },
    data: { label: "Researcher", role: "tools" },
  },
  {
    id: "coder",
    type: "agent",
    position: { x: 560, y: 80 },
    data: { label: "Coder", role: "synthesise" },
  },
  {
    id: "critic",
    type: "agent",
    position: { x: 840, y: 80 },
    data: { label: "Critic", role: "review" },
  },
];

const EDGES: Edge[] = [
  { id: "planner-researcher", source: "planner", target: "researcher" },
  { id: "researcher-coder", source: "researcher", target: "coder" },
  { id: "coder-critic", source: "coder", target: "critic" },
];

export function AgentGraphCanvas() {
  return (
    <ReactFlowProvider>
      <div className="h-full w-full">
        <ReactFlow
          nodes={NODES}
          edges={EDGES}
          nodeTypes={NODE_TYPES}
          fitView
          fitViewOptions={{ padding: 0.25 }}
          panOnScroll
          proOptions={{ hideAttribution: true }}
          colorMode="dark"
        >
          <Background gap={24} />
          <Controls
            position="bottom-right"
            showInteractive={false}
            className="!bg-bg-elev !border-border !rounded-md"
          />
          <MiniMap
            position="bottom-left"
            className="!bg-bg-elev !border-border !rounded-md"
            maskColor="rgba(11,13,18,0.7)"
          />
        </ReactFlow>
      </div>
    </ReactFlowProvider>
  );
}
