"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { Clapperboard, FileText, Lock, Unlock, Users } from "lucide-react";
import { ProductionStepper } from "@/components/layout/ProductionStepper";
import { useStudio } from "@/components/layout/StudioContext";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { SectionHeader, StatCard } from "@/components/ui/SectionHeader";
import { StatusBanner } from "@/components/ui/StatusBanner";
import { studioApi } from "@/services/api";
import type { ProjectDetail, RevisionHistory } from "@/types/studio";

export function ProjectDetailView({ projectId }: { projectId: string }) {
  const { setActiveProjectId } = useStudio();
  const [detail, setDetail] = useState<ProjectDetail | null>(null);
  const [history, setHistory] = useState<RevisionHistory[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [toggling, setToggling] = useState(false);

  const load = useCallback(async () => {
    try {
      const [proj, hist] = await Promise.all([
        studioApi.getProject(projectId),
        studioApi.getProjectHistory(projectId),
      ]);
      setDetail(proj);
      setHistory(hist);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao carregar projeto.");
    }
  }, [projectId]);

  useEffect(() => {
    setActiveProjectId(projectId);
    void load();
  }, [projectId, setActiveProjectId, load]);

  async function handleToggleAestheticApproval() {
    if (!detail?.memory) return;
    setToggling(true);
    try {
      await studioApi.approveProjectMemory(projectId, !detail.memory.aesthetic_approved);
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao atualizar aprovação.");
    } finally {
      setToggling(false);
    }
  }

  if (error) {
    return <StatusBanner tone="error" title="Projeto" message={error} />;
  }
  if (!detail) {
    return <p className="text-sm text-zinc-400">Carregando projeto...</p>;
  }

  const mem = detail.memory;

  return (
    <div className="space-y-6">
      <ProductionStepper activeStep="creative" />

      <SectionHeader
        eyebrow={`Projeto · ${detail.aspect_ratio}`}
        title={detail.title}
        description={detail.logline || detail.visual_style}
        actions={
          <>
            <Link href="/scripts">
              <Button variant="secondary" size="sm">
                <FileText className="h-3.5 w-3.5" />
                Roteiros
              </Button>
            </Link>
            <Link href="/characters">
              <Button variant="secondary" size="sm">
                <Users className="h-3.5 w-3.5" />
                Personagens
              </Button>
            </Link>
            <Link href="/storyboard">
              <Button size="sm">
                <Clapperboard className="h-3.5 w-3.5" />
                Storyboard
              </Button>
            </Link>
          </>
        }
      />

      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <StatCard label="Roteiros" value={detail.scripts_count} />
        <StatCard
          label="Cenas"
          value={detail.scenes_count}
          hint={`${detail.approved_scenes_count} aprovadas`}
        />
        <StatCard label="Personagens" value={detail.characters_count} />
        <StatCard label="Ambientes" value={detail.environments_count} />
      </div>

      {/* Memória Visual Permanente v1 */}
      <section className="space-y-4 rounded-xl border border-white/[0.08] bg-[#111114] p-5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-semibold text-zinc-100">
                Memória Visual & Direção Estética (ProjectMemory v1)
              </h2>
              <Badge tone="amber">v{mem?.version ?? 1}</Badge>
              <Badge tone={mem?.aesthetic_approved ? "green" : "neutral"}>
                {mem?.aesthetic_approved ? "Protegida (Aprovada)" : "Editável pela IA"}
              </Badge>
            </div>
            <p className="mt-1 text-xs text-zinc-400">
              Isolada exclusivamente para este projeto. Quando aprovada, reanálises futuras não sobrescrevem suas decisões estéticas.
            </p>
          </div>

          <Button
            size="sm"
            variant={mem?.aesthetic_approved ? "secondary" : "primary"}
            disabled={toggling}
            onClick={handleToggleAestheticApproval}
          >
            {mem?.aesthetic_approved ? (
              <>
                <Unlock className="h-3.5 w-3.5" />
                Desbloquear Estética
              </>
            ) : (
              <>
                <Lock className="h-3.5 w-3.5" />
                Aprovar & Proteger Estética
              </>
            )}
          </Button>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <div>
            <p className="text-[11px] uppercase tracking-wider text-zinc-500">Proposta Estética</p>
            <p className="mt-1 text-xs leading-relaxed text-zinc-300">
              {mem?.creative_direction || detail.visual_style}
            </p>
          </div>
          <div>
            <p className="text-[11px] uppercase tracking-wider text-zinc-500">Tom Cinematográfico</p>
            <p className="mt-1 text-xs leading-relaxed text-zinc-300">
              {mem?.cinematic_tone || "Definido pelo Creative Director durante a análise."}
            </p>
          </div>
          <div>
            <p className="text-[11px] uppercase tracking-wider text-zinc-500">Bíblia de Iluminação</p>
            <p className="mt-1 text-xs leading-relaxed text-zinc-300">
              {mem?.lighting_bible || "Ainda não extraída."}
            </p>
          </div>
          <div>
            <p className="text-[11px] uppercase tracking-wider text-zinc-500">Linguagem de Câmera</p>
            <p className="mt-1 text-xs leading-relaxed text-zinc-300">
              {mem?.camera_language || "Definida durante a análise de roteiro."}
            </p>
          </div>
          <div>
            <p className="text-[11px] uppercase tracking-wider text-zinc-500">Paleta Visual</p>
            <div className="mt-1.5 flex flex-wrap gap-1.5">
              {(mem?.color_palette ?? []).length === 0 ? (
                <span className="text-xs text-zinc-500">Ainda não extraída</span>
              ) : (
                mem?.color_palette.map((c) => (
                  <Badge key={c} tone="neutral">
                    {c}
                  </Badge>
                ))
              )}
            </div>
          </div>
          <div>
            <p className="text-[11px] uppercase tracking-wider text-zinc-500">
              Objetos Recorrentes ({mem?.recurring_objects.length ?? 0})
            </p>
            <div className="mt-1.5 flex flex-wrap gap-1.5">
              {(mem?.recurring_objects ?? []).length === 0 ? (
                <span className="text-xs text-zinc-500">Nenhum objeto registrado ainda</span>
              ) : (
                mem?.recurring_objects.map((obj, idx) => (
                  <Badge key={`${obj.name}-${idx}`} tone="amber">
                    {obj.name}
                  </Badge>
                ))
              )}
            </div>
          </div>
        </div>
      </section>

      {/* Histórico */}
      <section className="rounded-xl border border-white/[0.08] bg-[#111114] p-5">
        <h2 className="text-sm font-semibold text-zinc-100">Histórico de Revisões e Decisões</h2>
        <div className="mt-3 divide-y divide-white/[0.06]">
          {history.map((h) => (
            <div key={h.id} className="flex items-center justify-between py-2.5 text-xs">
              <div>
                <span className="font-mono text-[10px] uppercase text-[#D4A359]">{h.action}</span>
                <p className="text-zinc-300">{h.summary}</p>
              </div>
              <span className="font-mono text-[11px] text-zinc-500">v{h.version}</span>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
