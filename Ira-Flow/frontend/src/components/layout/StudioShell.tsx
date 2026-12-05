"use client";

import React from "react";
import { Sidebar } from "@/components/layout/Sidebar";
import { StudioProvider } from "@/components/layout/StudioContext";

export function StudioShell({ children }: { children: React.ReactNode }) {
  return (
    <StudioProvider>
      <div className="flex min-h-screen bg-[#09090B] text-zinc-100">
        <Sidebar />
        <main className="flex-1 overflow-y-auto">
          <div className="mx-auto max-w-6xl px-6 py-8 sm:px-8">{children}</div>
        </main>
      </div>
    </StudioProvider>
  );
}
