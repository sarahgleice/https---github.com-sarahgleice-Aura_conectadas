"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  Activity,
  ArrowRight,
  Clapperboard,
  FileText,
  FolderKanban,
  Library,
  Plus,
} from "lucide-react";
import { useStudio } from "@/components/layout/StudioContext";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import { SectionHeader, StatCard } from "@/components/ui/SectionHeader";
import { StatusBanner } from "@/components/ui/StatusBanner";
import { CreateProjectModal } from "@/features/projects/CreateProjectModal";
import { studioApi } from "@/services/api";
import type { DashboardData } from "@/types/studio";

export function DashboardView() {
  const { setActiveProjectId, refreshProjects, refreshSystemStatus } = useStudio();
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [modalOpen, setModalOpen] = useState(false);

  const load = useCallback(async () => {
    setError(null);
    try {
      const res = await studioApi.getDashboard();
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao carregar painel.");
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  return (
    <div className="space-y-8">
      <SectionHeader
        eyebrow="Estúdio Cinematográfico Inteligente"
        title="IRA FLOW"
        description="Da interpretação do roteiro à decupagem técnica, continuidade visual e preparação de geração audiovisual."
        actions={
          <>
            <Link href="/library">
              <Button variant="secondary">
                <Library className="h-4 w-4" />
                Biblioteca
              </Button>
            </Link>
            <Button onClick={() => setModalOpen(true)}>
              <Plus className="h-4 w-4" />
              Criar Projeto
            </Button>
          </>
        }
      />

      {error ? (
        <StatusBanner tone="error" title="Conexão com Backend" message={error} />
      ) : null}

      {data && !data.openrouter_configured ? (
        <StatusBanner
          tone="warning"
          title="OpenRouter API não configurada"
          message="A criação de projetos, roteiros e edição de storyboard funciona normalmente. Para executar a análise automática por agentes de IA, configure OPENROUTER_API_KEY no arquivo .env."
          action={
            <Link href="/settings">
              <Button size="sm" variant="secondary">
                Ver Configurações
              </Button>
            </Link>
          }
        />
      ) : null}

      {/* Indicadores de Produção Reais */}
      <section className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard
          label="Projetos"
          value={data?.metrics.projects_count ?? 0}
          hint="Produções cadastradas"
        />
        <StatCard
          label="Roteiros"
          value={data?.metrics.scripts_count ?? 0}
          hint="Versões armazenadas"
        />
        <StatCard
          label="Cenas Planejadas"
          value={data?.metrics.scenes_count ?? 0}
          hint={`${data?.metrics.approved_scenes_count ?? 0} aprovadas`}
        />
        <StatCard
          label="Jobs Preparados"
          value={data?.metrics.prepared_jobs_count ?? 0}
          hint={`${data?.metrics.generated_assets_count ?? 0} assets na biblioteca`}
        />
      </section>

      {/* Fluxo Principal do Estúdio */}
      <section className="rounded-xl border border-white/[0.08] bg-[#111114] p-5">
        <p className="font-mono text-[11px] uppercase tracking-wider text-zinc-400">
          Fluxo de Produção MVP 0.1
        </p>
        <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-zinc-300">
          {[
            { label: "1. Novo Projeto", href: "/projects" },
            { label: "2. Inserir & Analisar Roteiro", href: "/scripts" },
            { label: "3. Revisar Storyboard & Skills", href: "/storyboard" },
            { label: "4. Validar Bíblias Visuais", href: "/characters" },
            { label: "5. Preparar Geração", href: "/generations" },
          ].map((step, i) => (
            <React.Fragment key={step.label}>
              <Link
                href={step.href}
                className="rounded-md border border-white/10 bg-[#18181D] px-3 py-1.5 hover:border-[#D4A359]/40 hover:text-zinc-100"
              >
                {step.label}
              </Link>
              {i < 4 ? <ArrowRight className="h-3.5 w-3.5 text-zinc-600" /> : null}
            </React.Fragment>
          ))}
        </div>
      </section>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-5">
        {/* Lista de Projetos Recentes */}
        <section className="space-y-3 lg:col-span-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-zinc-100">Projetos Recentes</h2>
            <Link href="/projects" className="text-xs text-zinc-400 hover:text-[#D4A359]">
              Ver todos
            </Link>
          </div>

          {!data || data.recent_projects.length === 0 ? (
            <EmptyState
              icon={FolderKanban}
              title="Nenhum projeto iniciado ainda"
              description="Crie seu primeiro projeto audiovisual para organizar roteiros, bíblias visuais, storyboards e direção cinematográfica."
              action={
                <Button size="sm" onClick={() => setModalOpen(true)}>
                  <Plus className="h-3.5 w-3.5" />
                  Criar Primeiro Projeto
                </Button>
              }
            />
          ) : (
            <div className="space-y-2.5">
              {data.recent_projects.map((project) => (
                <Link
                  key={project.id}
                  href={`/projects/${project.id}`}
                  onClick={() => setActiveProjectId(project.id)}
                  className="flex items-center justify-between rounded-xl border border-white/[0.08] bg-[#111114] px-4 py-3.5 transition-colors hover:border-white/20 hover:bg-[#15151A]"
                >
                  <div className="min-w-0 pr-4">
                    <div className="flex items-center gap-2.5">
                      <p className="truncate text-sm font-medium text-zinc-100">
                        {project.title}
                      </p>
                      <Badge tone={project.status === "in_production" ? "amber" : "neutral"}>
                        {project.status}
                      </Badge>
                    </div>
                    <p className="mt-1 truncate text-xs text-zinc-400">
                      {project.logline || project.visual_style}
                    </p>
                  </div>
                  <div className="flex shrink-0 items-center gap-3 text-xs text-zinc-500">
                    <span className="font-mono">{project.aspect_ratio}</span>
                    <ArrowRight className="h-4 w-4" />
                  </div>
                </Link>
              ))}
            </div>
          )}
        </section>

        {/* Atividades Recentes */}
        <section className="space-y-3 lg:col-span-2">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-zinc-100">Atividades Recentes</h2>
            <span className="font-mono text-[11px] text-zinc-500">Auditoria</span>
          </div>

          {!data || data.recent_activities.length === 0 ? (
            <EmptyState
              icon={Activity}
              title="Sem atividades registradas"
              description="As criações de projetos, análises de roteiro e aprovações de cena aparecerão aqui automaticamente."
            />
          ) : (
            <div className="divide-y divide-white/[0.06] rounded-xl border border-white/[0.08] bg-[#111114]">
              {data.recent_activities.map((item) => (
                <div key={item.id} className="px-4 py-3">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-[10px] uppercase tracking-wider text-[#D4A359]">
                      {item.entity_type} · {item.action}
                    </span>
                    <span className="font-mono text-[10px] text-zinc-500">v{item.version}</span>
                  </div>
                  <p className="mt-1 text-xs leading-relaxed text-zinc-300">{item.summary}</p>
                </div>
              ))}
            </div>
          )}

          {/* Atalhos Rápidos */}
          <div className="grid grid-cols-2 gap-2.5 pt-1">
            <Link
              href="/scripts"
              className="flex items-center gap-2 rounded-lg border border-white/[0.08] bg-[#111114] px-3 py-2.5 text-xs text-zinc-300 hover:border-white/20"
            >
              <FileText className="h-3.5 w-3.5 text-[#D4A359]" />
              Inserir Roteiro
            </Link>
            <Link
              href="/storyboard"
              className="flex items-center gap-2 rounded-lg border border-white/[0.08] bg-[#111114] px-3 py-2.5 text-xs text-zinc-300 hover:border-white/20"
            >
              <Clapperboard className="h-3.5 w-3.5 text-[#D4A359]" />
              Abrir Storyboard
            </Link>
          </div>
        </section>
      </div>

      <CreateProjectModal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        onCreated={(project) => {
          setActiveProjectId(project.id);
          void refreshProjects();
          void refreshSystemStatus();
          void load();
        }}
      />
    </div>
  );
}
