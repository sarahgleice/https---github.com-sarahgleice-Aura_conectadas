"use client";

import React, { useEffect, useState } from "react";
import { Bot, Cpu, ShieldCheck, Sparkles } from "lucide-react";
import { Badge } from "@/components/ui/Badge";
import { SectionHeader } from "@/components/ui/SectionHeader";
import { StatusBanner } from "@/components/ui/StatusBanner";
import { studioApi } from "@/services/api";
import type { AgentInfo, SkillInfo, SystemStatus } from "@/types/studio";

export function SettingsView() {
  const [status, setStatus] = useState<SystemStatus | null>(null);
  const [skills, setSkills] = useState<SkillInfo[]>([]);
  const [agents, setAgents] = useState<AgentInfo[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([studioApi.getSystemStatus(), studioApi.getSkills(), studioApi.getAgents()])
      .then(([st, sk, ag]) => {
        setStatus(st);
        setSkills(sk);
        setAgents(ag);
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Erro ao carregar sistema."));
  }, []);

  return (
    <div className="space-y-8">
      <SectionHeader
        eyebrow="Infraestrutura & Governança"
        title="Configurações do Estúdio"
        description="Diagnóstico de ambiente, seleção centralizada de modelos OpenRouter por agente, Skills cinematográficas e arquitetura."
      />

      {error ? <StatusBanner tone="error" title="Backend Offline" message={error} /> : null}

      {status ? (
        <section className="grid grid-cols-1 gap-4 rounded-xl border border-white/[0.08] bg-[#111114] p-5 sm:grid-cols-2 lg:grid-cols-3">
          <div>
            <p className="text-[11px] uppercase tracking-wider text-zinc-500">OpenRouter API Key</p>
            <div className="mt-1.5">
              <Badge tone={status.openrouter_configured ? "green" : "amber"}>
                {status.openrouter_configured ? "Configurada (.env)" : "Não configurada"}
              </Badge>
            </div>
          </div>
          <div>
            <p className="text-[11px] uppercase tracking-wider text-zinc-500">Modelo Padrão & Resiliência</p>
            <p className="mt-1.5 font-mono text-xs text-zinc-200">
              {status.openrouter_default_model}
            </p>
            <p className="mt-0.5 font-mono text-[11px] text-zinc-500">
              Timeout: {status.openrouter_timeout_seconds}s · Retries: {status.openrouter_max_retries}
            </p>
          </div>
          <div>
            <p className="text-[11px] uppercase tracking-wider text-zinc-500">Banco de Dados</p>
            <p className="mt-1.5 font-mono text-xs text-zinc-200">
              {status.database_dialect.toUpperCase()} · Alembic (v{status.version})
            </p>
          </div>
          <div>
            <p className="text-[11px] uppercase tracking-wider text-zinc-500">FFmpeg Local</p>
            <div className="mt-1.5">
              <Badge tone={status.ffmpeg_available ? "green" : "neutral"}>
                {status.ffmpeg_available ? "Disponível" : "Não instalado (Fase futura)"}
              </Badge>
            </div>
          </div>
          <div className="sm:col-span-2">
            <p className="text-[11px] uppercase tracking-wider text-zinc-500">Storage Local</p>
            <p className="mt-1.5 truncate font-mono text-xs text-zinc-300">{status.storage_path}</p>
          </div>
        </section>
      ) : null}

      {/* Modelos Configurados por Papel de Agente */}
      {status?.role_models ? (
        <section className="space-y-3">
          <div className="flex items-center gap-2">
            <Cpu className="h-4 w-4 text-[#D4A359]" />
            <h2 className="text-sm font-semibold text-zinc-100">
              Configuração Centralizada de Modelos (ModelConfigRegistry)
            </h2>
          </div>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {Object.entries(status.role_models).map(([role, cfg]) => (
              <div
                key={role}
                className="rounded-xl border border-white/[0.08] bg-[#111114] px-4 py-3"
              >
                <p className="font-mono text-[11px] uppercase text-[#D4A359]">{role}</p>
                <p className="mt-1 truncate font-mono text-xs text-zinc-200">{cfg.model}</p>
                <p className="mt-1 font-mono text-[11px] text-zinc-500">
                  temp={cfg.temperature} · max_tokens={cfg.max_tokens}
                </p>
              </div>
            ))}
          </div>
        </section>
      ) : null}

      {/* Skills Carregadas */}
      <section className="space-y-3">
        <div className="flex items-center gap-2">
          <Sparkles className="h-4 w-4 text-[#D4A359]" />
          <h2 className="text-sm font-semibold text-zinc-100">
            Sistema de Skills ({skills.length})
          </h2>
        </div>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          {skills.map((skill) => (
            <div
              key={skill.slug}
              className="rounded-xl border border-white/[0.08] bg-[#111114] p-4"
            >
              <div className="flex items-center justify-between">
                <h3 className="font-mono text-xs font-semibold text-[#D4A359]">{skill.name}</h3>
                <Badge tone="neutral">v{skill.version}</Badge>
              </div>
              <p className="mt-2 text-xs leading-relaxed text-zinc-400">{skill.description}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Arquitetura dos 7 Agentes */}
      <section className="space-y-3">
        <div className="flex items-center gap-2">
          <Bot className="h-4 w-4 text-[#D4A359]" />
          <h2 className="text-sm font-semibold text-zinc-100">
            Arquitetura dos Agentes ({agents.length})
          </h2>
        </div>
        <div className="divide-y divide-white/[0.06] rounded-xl border border-white/[0.08] bg-[#111114]">
          {agents.map((ag) => (
            <div
              key={ag.slug}
              className="flex flex-col gap-2 px-4 py-3.5 sm:flex-row sm:items-center sm:justify-between"
            >
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-mono text-xs text-[#D4A359]">0{ag.order}</span>
                  <h3 className="text-sm font-medium text-zinc-100">{ag.name}</h3>
                  <Badge tone={ag.status === "active" ? "green" : "amber"}>{ag.status}</Badge>
                </div>
                <p className="mt-1 text-xs text-zinc-400">{ag.role}</p>
              </div>
              <div className="flex items-center gap-1.5">
                <ShieldCheck className="h-3.5 w-3.5 text-zinc-500" />
                <span className="font-mono text-[11px] text-zinc-500">
                  {ag.skills_used.join(", ")}
                </span>
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
