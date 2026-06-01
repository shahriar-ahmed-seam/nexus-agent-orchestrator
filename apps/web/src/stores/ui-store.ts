"use client";

import { create } from "zustand";

/**
 * Cold UI state. Stream events are FORBIDDEN from writing here — that's why
 * this file imports nothing from `@/streams`.
 */
export interface UiState {
  sidebarOpen: boolean;
  detailPanelOpen: boolean;
  toggleSidebar: () => void;
  toggleDetailPanel: () => void;
  setSidebarOpen: (open: boolean) => void;
  setDetailPanelOpen: (open: boolean) => void;
}

export const useUiStore = create<UiState>((set) => ({
  sidebarOpen: true,
  detailPanelOpen: true,
  toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
  toggleDetailPanel: () => set((s) => ({ detailPanelOpen: !s.detailPanelOpen })),
  setSidebarOpen: (open) => set({ sidebarOpen: open }),
  setDetailPanelOpen: (open) => set({ detailPanelOpen: open }),
}));
