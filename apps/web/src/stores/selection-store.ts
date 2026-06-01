"use client";

import { create } from "zustand";

export interface SelectionState {
  selectedRunId: string | null;
  selectedNodeId: string | null;
  setSelectedRunId: (id: string | null) => void;
  setSelectedNodeId: (id: string | null) => void;
}

export const useSelectionStore = create<SelectionState>((set) => ({
  selectedRunId: null,
  selectedNodeId: null,
  setSelectedRunId: (id) => set({ selectedRunId: id }),
  setSelectedNodeId: (id) => set({ selectedNodeId: id }),
}));
