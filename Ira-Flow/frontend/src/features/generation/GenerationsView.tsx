"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Cpu, PlayCircle } from "lucide-react";
import { useStudio } from "@/components/layout/StudioContext";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import { SectionHeader } from "@/components/ui/SectionHeader";
import { StatusBanner } from "@/components/ui/StatusBanner";
import { studioApi } from "@/services/api";
import type { GenerationJobItem, ProviderItem, SceneItem } from "@/types/studio";

export function GenerationsView() {
  const { activeProject, activeProjectId } = useStudio();
  const [jobs, setJobs] = useState<GenerationJobItem[]>([]);
  const [approvedScenes, setApprovedScenes] = useState<SceneItem[]>([]);
  const [providers, setProviders] = useState<ProviderItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [info, setInfo] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const [provList, jobList, sceneList] = await Promise.all([
        studioApi.listProviders(),
        studioApi.listGenerationJobs(activeProjectId || undefined),
        activeProjectId ? studioApi.listScenes(activeProjectId) : Promise.resolve([]),
      ]);
      setProviders(provList);
      setJobs(jobList);
      setApprovedScenes(sceneList.filter((s) => s.approval_status === "approved"));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao carregar gerações.");
    }
  }, [activeProjectId]);

  useEffect(() => {
    void load();
  }, [load]);

  async function handlePrepare(scene: SceneItem) {
    setError(null);
    setInfo(null);
    try {
      const job = await studioApi.prepareGeneration({
        scene_id: scene.id,
        provider_slug: "openrouter-video",
        target_model: "pending-validation",
        aspect_ratio: activeProject?.aspect_ratio ?? "16:9",
        resolution: "720p",
      });
      setInfo(
        `Job #${job.attempt_number} criado para Cena ${scene.scene_number} com status '${job.status}'.`
      );
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao preparar job.");
    }
  }

  return (
    <div className="space-y-6">
      <SectionHeader
        eyebrow="Orquestração Audiovisual"
        title="Gerações"
        description="Preparação de payloads técnicos para cenas aprovadas e catálogo de provedores avaliados. Nenhuma geração simulada."
      />

      <StatusBanner
        tone="info"
        title="Modo MVP 0.1 — Preparação Validada"
        message="Nesta etapa inicial, cenas aprovadas geram jobs estruturados (`awaiting_provider`) prontos para disparo. A execução real de vídeo será ativada após validação formal das credenciais e limites do provedor escolhido."
      />

      {error ? <StatusBanner tone="error" title="Erro" message={error} /> : null}
      {info ? <StatusBanner tone="info" title="Job Preparado" message={info} /> : null}

      {/* Cenas Aprovadas prontas para enfileirar */}
      <section className="space-y-3">
        <h2 className="text-sm font-semibold text-zinc-100">
          Cenas Aprovadas Prontas para Preparação ({approvedScenes.length})
        </h2>
        {approvedScenes.length === 0 ? (
          <EmptyState
            icon={PlayCircle}
            title="Nenhuma cena aprovada ainda"
            description="Aprove cenas na tela Storyboards para habilitar a preparação de payloads técnicos de geração."
          />
        ) : (
          <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
            {approvedScenes.map((scene) => (
              <div
                key={scene.id}
                className="flex items-center justify-between rounded-xl border border-white/[0.08] bg-[#111114] px-4 py-3.5"
              >
                <div>
                  <p className="text-sm font-medium text-zinc-100">
                    Cena {scene.scene_number}: {scene.title}
                  </p>
                  <p className="mt-0.5 font-mono text-[11px] text-zinc-500">
                    {scene.shot_type} · {scene.duration_seconds}s · v{scene.version}
                  </p>
                </div>
                <Button size="sm" onClick={() => handlePrepare(scene)}>
                  Preparar Job
                </Button>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Fila de Jobs */}
      <section className="space-y-3">
        <h2 className="text-sm font-semibold text-zinc-100">
          Fila de Jobs Preparados ({jobs.length})
        </h2>
        {jobs.length === 0 ? (
          <EmptyState
            icon={Cpu}
            title="Nenhum job na fila"
            description="Quando você preparar uma cena aprovada, o payload técnico validado ficará registrado aqui para envio ao provedor."
          />
        ) : (
          <div className="space-y-3">
            {jobs.map((job) => (
              <div
                key={job.id}
                className="rounded-xl border border-white/[0.08] bg-[#111114] p-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-xs text-[#D4A359]">
                      Tentativa #{job.attempt_number}
                    </span>
                    <span className="text-xs text-zinc-300">
                      {job.provider_slug} · {job.target_model}
                    </span>
                  </div>
                  <Badge tone="amber">{job.status}</Badge>
                </div>
                <pre className="mt-3 max-h-40 overflow-y-auto rounded-lg border border-white/[0.06] bg-[#09090B] p-3 font-mono text-[11px] text-zinc-400">
                  {JSON.stringify(job.request_payload, null, 2)}
                </pre>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Provedores de Vídeo Avaliados */}
      <section className="space-y-3">
        <h2 className="text-sm font-semibold text-zinc-100">
          Catálogo de Provedores Avaliados ({providers.length})
        </h2>
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
          {providers.map((prov) => (
            <div
              key={prov.id}
              className="rounded-xl border border-white/[0.08] bg-[#111114] p-4"
            >
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold text-zinc-100">{prov.name}</h3>
                <Badge tone={prov.is_enabled ? "green" : "neutral"}>{prov.status}</Badge>
              </div>
              <p className="mt-1 font-mono text-[11px] uppercase text-zinc-500">
                Categoria: {prov.category}
              </p>
              {prov.pricing_notes ? (
                <p className="mt-2 text-xs leading-relaxed text-zinc-400">{prov.pricing_notes}</p>
              ) : null}
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
