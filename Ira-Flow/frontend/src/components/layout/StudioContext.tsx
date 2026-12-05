"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { studioApi } from "@/services/api";
import type { Project, SystemStatus } from "@/types/studio";

interface StudioContextValue {
  projects: Project[];
  activeProjectId: string;
  activeProject: Project | null;
  setActiveProjectId: (id: string) => void;
  refreshProjects: () => Promise<void>;
  systemStatus: SystemStatus | null;
  refreshSystemStatus: () => Promise<void>;
}

const StudioContext = createContext<StudioContextValue | undefined>(undefined);

export function StudioProvider({ children }: { children: React.ReactNode }) {
  const [projects, setProjects] = useState<Project[]>([]);
  const [activeProjectId, setActiveProjectIdState] = useState<string>("");
  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null);

  const refreshProjects = useCallback(async () => {
    try {
      const list = await studioApi.listProjects();
      setProjects(list);
      setActiveProjectIdState((prev) => {
        if (prev && list.some((p) => p.id === prev)) return prev;
        const stored =
          typeof window !== "undefined" ? window.localStorage.getItem("ira_flow_active_project") : null;
        if (stored && list.some((p) => p.id === stored)) return stored;
        return list[0]?.id ?? "";
      });
    } catch {
      // Erros são exibidos nas páginas específicas
    }
  }, []);

  const refreshSystemStatus = useCallback(async () => {
    try {
      const status = await studioApi.getSystemStatus();
      setSystemStatus(status);
    } catch {
      setSystemStatus(null);
    }
  }, []);

  useEffect(() => {
    void refreshProjects();
    void refreshSystemStatus();
  }, [refreshProjects, refreshSystemStatus]);

  const setActiveProjectId = useCallback((id: string) => {
    setActiveProjectIdState(id);
    if (typeof window !== "undefined") {
      window.localStorage.setItem("ira_flow_active_project", id);
    }
  }, []);

  const activeProject = projects.find((p) => p.id === activeProjectId) ?? null;

  return (
    <StudioContext.Provider
      value={{
        projects,
        activeProjectId,
        activeProject,
        setActiveProjectId,
        refreshProjects,
        systemStatus,
        refreshSystemStatus,
      }}
    >
      {children}
    </StudioContext.Provider>
  );
}

export function useStudio() {
  const ctx = useContext(StudioContext);
  if (!ctx) {
    throw new Error("useStudio deve ser usado dentro de StudioProvider");
  }
  return ctx;
}
