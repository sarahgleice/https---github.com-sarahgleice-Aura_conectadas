"use client";

import React, { useState } from "react";
import Link from "next/link";
import { ArrowRight, FolderKanban, Plus, Trash2 } from "lucide-react";
import { useStudio } from "@/components/layout/StudioContext";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import { SectionHeader } from "@/components/ui/SectionHeader";
import { CreateProjectModal } from "@/features/projects/CreateProjectModal";
import { studioApi } from "@/services/api";

export function ProjectsView() {
  const { projects, activeProjectId, setActiveProjectId, refreshProjects } = useStudio();
  const [modalOpen, setModalOpen] = useState(false);

  async function handleDelete(id: string, title: string) {
    if (!window.confirm(`Excluir o projeto "${title}" e todos os seus roteiros e cenas?`)) return;
    await studioApi.deleteProject(id);
    await refreshProjects();
  }

  return (
    <div className="space-y-6">
      <SectionHeader
        eyebrow="Produções"
        title="Meus Projetos"
        description="Gerencie seus projetos audiovisuais, estilos visuais e memórias de continuidade."
        actions={
          <Button onClick={() => setModalOpen(true)}>
            <Plus className="h-4 w-4" />
            Novo Projeto
          </Button>
        }
      />

      {projects.length === 0 ? (
        <EmptyState
          icon={FolderKanban}
          title="Nenhum projeto cadastrado"
          description="Crie um projeto para começar a inserir roteiros, construir a Character/Environment Bible e planejar cenas."
          action={
            <Button size="sm" onClick={() => setModalOpen(true)}>
              <Plus className="h-3.5 w-3.5" />
              Criar Projeto
            </Button>
          }
        />
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {projects.map((p) => {
            const isSelected = p.id === activeProjectId;
            return (
              <div
                key={p.id}
                className={`flex flex-col justify-between rounded-xl border p-5 transition-colors ${
                  isSelected
                    ? "border-[#D4A359]/40 bg-[#141418]"
                    : "border-white/[0.08] bg-[#111114]"
                }`}
              >
                <div>
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h3 className="text-base font-semibold text-zinc-100">{p.title}</h3>
                      <p className="mt-0.5 font-mono text-[11px] text-zinc-500">
                        {p.aspect_ratio} · v{p.version}
                        {p.genre ? ` · ${p.genre}` : ""}
                      </p>
                    </div>
                    <Badge tone={p.status === "in_production" ? "amber" : "neutral"}>
                      {p.status}
                    </Badge>
                  </div>
                  <p className="mt-3 text-xs leading-relaxed text-zinc-400">
                    {p.logline || p.visual_style}
                  </p>
                </div>

                <div className="mt-5 flex items-center justify-between border-t border-white/[0.06] pt-3.5">
                  <div className="flex items-center gap-2">
                    <Button
                      size="sm"
                      variant={isSelected ? "secondary" : "ghost"}
                      onClick={() => setActiveProjectId(p.id)}
                    >
                      {isSelected ? "Em foco" : "Selecionar"}
                    </Button>
                    <button
                      onClick={() => handleDelete(p.id, p.title)}
                      className="rounded-lg p-1.5 text-zinc-500 hover:bg-red-950/50 hover:text-red-300 cursor-pointer"
                      title="Excluir projeto"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>

                  <Link
                    href={`/projects/${p.id}`}
                    onClick={() => setActiveProjectId(p.id)}
                    className="inline-flex items-center gap-1.5 text-xs font-medium text-[#D4A359] hover:underline"
                  >
                    Detalhes & Memória
                    <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                </div>
              </div>
            );
          })}
        </div>
      )}

      <CreateProjectModal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        onCreated={(created) => {
          setActiveProjectId(created.id);
          void refreshProjects();
        }}
      />
    </div>
  );
}
