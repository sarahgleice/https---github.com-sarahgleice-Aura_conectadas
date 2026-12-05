"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Clapperboard,
  Cpu,
  FileText,
  Film,
  FolderKanban,
  LayoutDashboard,
  Library,
  MapPin,
  Settings,
  Users,
} from "lucide-react";
import { useStudio } from "@/components/layout/StudioContext";

const NAV_ITEMS = [
  { href: "/", label: "Visão geral", icon: LayoutDashboard },
  { href: "/projects", label: "Meus projetos", icon: FolderKanban },
  { href: "/scripts", label: "Novo roteiro", icon: FileText },
  { href: "/storyboard", label: "Storyboards", icon: Clapperboard },
  { href: "/characters", label: "Personagens", icon: Users },
  { href: "/environments", label: "Ambientes", icon: MapPin },
  { href: "/generations", label: "Gerações", icon: Cpu },
  { href: "/library", label: "Biblioteca", icon: Library },
  { href: "/settings", label: "Configurações", icon: Settings },
];

export function Sidebar() {
  const pathname = usePathname();
  const { projects, activeProjectId, setActiveProjectId, systemStatus } = useStudio();

  return (
    <aside className="flex w-64 shrink-0 flex-col border-r border-white/[0.08] bg-[#0B0B0E]">
      <div className="flex items-center gap-3 border-b border-white/[0.08] px-5 py-5">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-[#D4A359]/40 bg-[#D4A359]/10 text-[#D4A359]">
          <Film className="h-4 w-4" />
        </div>
        <div>
          <p className="text-sm font-semibold tracking-[0.14em] text-zinc-100">IRA FLOW</p>
          <p className="font-mono text-[10px] uppercase tracking-widest text-zinc-500">
            Studio MVP 0.1
          </p>
        </div>
      </div>

      {/* Seletor de Projeto Ativo */}
      <div className="border-b border-white/[0.06] px-4 py-3.5">
        <label
          htmlFor="active-project-select"
          className="block font-mono text-[10px] uppercase tracking-wider text-zinc-500"
        >
          Projeto em foco
        </label>
        <select
          id="active-project-select"
          value={activeProjectId}
          onChange={(e) => setActiveProjectId(e.target.value)}
          className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#141418] px-2.5 py-1.5 text-xs text-zinc-200 outline-none focus:border-[#D4A359]/50"
        >
          {projects.length === 0 ? (
            <option value="">Nenhum projeto criado</option>
          ) : (
            projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.title}
              </option>
            ))
          )}
        </select>
      </div>

      <nav className="flex-1 space-y-0.5 px-3 py-4">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const active =
            item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);

          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 rounded-lg px-3 py-2 text-[13px] font-medium transition-colors duration-150 ${
                active
                  ? "bg-white/[0.07] text-zinc-100 border border-white/[0.08]"
                  : "text-zinc-400 hover:bg-white/[0.04] hover:text-zinc-200 border border-transparent"
              }`}
            >
              <Icon
                className={`h-4 w-4 shrink-0 ${active ? "text-[#D4A359]" : "text-zinc-500"}`}
              />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>

      {/* Indicador discreto de status do motor */}
      <div className="border-t border-white/[0.06] px-4 py-3.5">
        <div className="flex items-center justify-between text-[11px]">
          <span className="text-zinc-500">OpenRouter IA</span>
          <span
            className={`inline-flex items-center gap-1.5 font-mono ${
              systemStatus?.openrouter_configured ? "text-emerald-400" : "text-amber-400/90"
            }`}
          >
            <span
              className={`h-1.5 w-1.5 rounded-full ${
                systemStatus?.openrouter_configured ? "bg-emerald-400" : "bg-amber-400"
              }`}
            />
            {systemStatus === null
              ? "Offline"
              : systemStatus.openrouter_configured
                ? "Conectado"
                : "Pendente"}
          </span>
        </div>
      </div>
    </aside>
  );
}
