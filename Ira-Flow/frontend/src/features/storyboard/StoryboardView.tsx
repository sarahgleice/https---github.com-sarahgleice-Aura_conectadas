"use client";

import React, { useCallback, useEffect, useState } from "react";
import {
  AlertTriangle,
  Ban,
  Check,
  ChevronDown,
  ChevronUp,
  Clapperboard,
  Cpu,
  RefreshCw,
  ShieldCheck,
  SlidersHorizontal,
  Sparkles,
  X,
} from "lucide-react";
import { ProductionStepper } from "@/components/layout/ProductionStepper";
import { useStudio } from "@/components/layout/StudioContext";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import { SectionHeader } from "@/components/ui/SectionHeader";
import { StatusBanner } from "@/components/ui/StatusBanner";
import { studioApi } from "@/services/api";
import type { SceneItem } from "@/types/studio";

export function StoryboardView() {
  const { activeProject, activeProjectId } = useStudio();
  const [scenes, setScenes] = useState<SceneItem[]>([]);
  const [selectedScene, setSelectedScene] = useState<SceneItem | null>(null);
  const [saving, setSaving] = useState(false);
  const [reinterpreting, setReinterpreting] = useState(false);
  const [guidance, setGuidance] = useState("");
  const [showPrompt, setShowPrompt] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadScenes = useCallback(async () => {
    if (!activeProjectId) {
      setScenes([]);
      return;
    }
    try {
      const list = await studioApi.listScenes(activeProjectId);
      setScenes(list);
      setSelectedScene((prev) =>
        prev ? (list.find((s) => s.id === prev.id) ?? null) : null
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao carregar storyboard.");
    }
  }, [activeProjectId]);

  useEffect(() => {
    void loadScenes();
  }, [loadScenes]);

  async function handleSaveScene(e: React.FormEvent) {
    e.preventDefault();
    if (!selectedScene) return;
    setSaving(true);
    setError(null);
    setFeedback(null);
    try {
      const updated = await studioApi.updateScene(selectedScene.id, {
        title: selectedScene.title,
        slugline: selectedScene.slugline,
        location: selectedScene.location,
        time_of_day: selectedScene.time_of_day,
        emotional_tone: selectedScene.emotional_tone,
        narrative_context: selectedScene.narrative_context,
        shot_type: selectedScene.shot_type,
        framing: selectedScene.framing,
        camera_angle: selectedScene.camera_angle,
        lens: selectedScene.lens,
        depth_of_field: selectedScene.depth_of_field,
        camera_movement: selectedScene.camera_movement,
        composition: selectedScene.composition,
        main_action: selectedScene.main_action,
        visual_description: selectedScene.visual_description,
        lighting: selectedScene.lighting,
        color_temperature: selectedScene.color_temperature,
        color_palette: selectedScene.color_palette,
        atmosphere: selectedScene.atmosphere,
        duration_seconds: Number(selectedScene.duration_seconds),
        continuity_notes: selectedScene.continuity_notes,
        director_notes: selectedScene.director_notes,
      });
      setSelectedScene(updated);
      setFeedback(
        `Cena ${updated.scene_number} salva e prompt universal recompilado (v${updated.version}).`
      );
      await loadScenes();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao salvar cena.");
    } finally {
      setSaving(false);
    }
  }

  async function handleApproval(
    sceneId: string,
    action: "approve" | "reject" | "request_revision"
  ) {
    setError(null);
    setFeedback(null);
    try {
      const updated = await studioApi.approveScene(
        sceneId,
        action,
        selectedScene?.director_notes ?? undefined
      );
      setSelectedScene(updated);
      const labelMap = {
        approve: "aprovada para preparação de geração",
        reject: "rejeitada pelo diretor",
        request_revision: "marcada para revisão",
      };
      setFeedback(`Cena ${updated.scene_number} ${labelMap[action]}.`);
      await loadScenes();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao atualizar status da cena.");
    }
  }

  async function handleReinterpret(sceneId: string) {
    setReinterpreting(true);
    setError(null);
    setFeedback(null);
    try {
      const updated = await studioApi.reinterpretScene(sceneId, {
        director_guidance: guidance.trim() || undefined,
      });
      setSelectedScene(updated);
      setGuidance("");
      setFeedback(
        `Cena ${updated.scene_number} reinterpretada pelo Cinematographer + Prompt Engineer (v${updated.version}).`
      );
      await loadScenes();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao reinterpretar cena com IA.");
    } finally {
      setReinterpreting(false);
    }
  }

  async function handlePrepareGeneration(scene: SceneItem) {
    setError(null);
    setFeedback(null);
    try {
      const job = await studioApi.prepareGeneration({
        scene_id: scene.id,
        provider_slug: "openrouter-video",
        target_model: "pending-validation",
        aspect_ratio: activeProject?.aspect_ratio ?? "16:9",
        resolution: "720p",
      });
      setFeedback(
        `Job #${job.attempt_number} preparado na fila (${job.status}). Acompanhe na aba Gerações.`
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao preparar geração.");
    }
  }

  return (
    <div className="space-y-6">
      <ProductionStepper activeStep="storyboard" />

      <SectionHeader
        eyebrow="Decupagem, Supervisão & Aprovação"
        title="Storyboards"
        description={
          activeProject
            ? `Cenas planejadas para "${activeProject.title}". Edite parâmetros cinematográficos, audite traços da Bíblia, aprove ou solicite nova interpretação por IA.`
            : "Selecione um projeto para visualizar o storyboard."
        }
      />

      {error ? <StatusBanner tone="error" title="Storyboard" message={error} /> : null}
      {feedback ? <StatusBanner tone="info" title="Atualização" message={feedback} /> : null}

      {!activeProjectId || scenes.length === 0 ? (
        <EmptyState
          icon={Clapperboard}
          title="Nenhuma cena planejada neste projeto"
          description="Insira um roteiro na aba 'Novo roteiro' e execute a análise por agentes para gerar o storyboard estruturado."
        />
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          {/* Lista de Cenas */}
          <div className={`space-y-3 ${selectedScene ? "lg:col-span-5" : "lg:col-span-12"}`}>
            {scenes.map((scene) => {
              const isSelected = selectedScene?.id === scene.id;
              const statusTone =
                scene.approval_status === "approved"
                  ? "green"
                  : scene.approval_status === "rejected" ||
                      scene.approval_status === "needs_revision"
                    ? "red"
                    : "neutral";
              const statusLabel =
                scene.approval_status === "approved"
                  ? "Aprovada"
                  : scene.approval_status === "rejected"
                    ? "Rejeitada"
                    : scene.approval_status === "needs_revision"
                      ? "Revisar"
                      : "Pendente";

              return (
                <div
                  key={scene.id}
                  onClick={() => setSelectedScene(scene)}
                  className={`cursor-pointer rounded-xl border p-4 transition-colors ${
                    isSelected
                      ? "border-[#D4A359]/60 bg-[#15151A]"
                      : "border-white/[0.08] bg-[#111114] hover:border-white/20"
                  }`}
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2.5">
                      <span className="rounded-md bg-zinc-900 px-2 py-0.5 font-mono text-xs font-semibold text-[#D4A359]">
                        CENA {String(scene.scene_number).padStart(2, "0")}
                      </span>
                      <h3 className="text-sm font-semibold text-zinc-100">{scene.title}</h3>
                    </div>

                    <div className="flex items-center gap-1.5">
                      <Badge
                        tone={
                          scene.continuity_status === "verified"
                            ? "green"
                            : scene.continuity_status === "warning"
                              ? "amber"
                              : "neutral"
                        }
                      >
                        {scene.continuity_status === "verified" ? "Continuidade OK" : "Verificar"}
                      </Badge>
                      <Badge tone={statusTone}>{statusLabel}</Badge>
                    </div>
                  </div>

                  <p className="mt-1.5 font-mono text-[11px] text-zinc-500">
                    {scene.slugline}
                    {scene.emotional_tone ? ` · Tom: ${scene.emotional_tone}` : ""}
                  </p>
                  <p className="mt-2 text-xs leading-relaxed text-zinc-300">
                    {scene.visual_description || scene.narrative_context || scene.narrative_summary}
                  </p>

                  <div className="mt-3 flex flex-wrap gap-1.5 font-mono text-[11px] text-zinc-400">
                    <span className="rounded bg-zinc-900 px-2 py-0.5">{scene.shot_type}</span>
                    <span className="rounded bg-zinc-900 px-2 py-0.5">{scene.lens}</span>
                    <span className="rounded bg-zinc-900 px-2 py-0.5">{scene.camera_angle}</span>
                    <span className="rounded bg-zinc-900 px-2 py-0.5">{scene.camera_movement}</span>
                    <span className="rounded bg-zinc-900 px-2 py-0.5">
                      {scene.estimated_duration}s
                    </span>
                  </div>

                  {scene.continuity_warnings.length > 0 ? (
                    <div className="mt-3 flex items-start gap-2 rounded-lg border border-amber-500/25 bg-amber-950/20 px-3 py-2 text-[11px] text-amber-200">
                      <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                      <span>{scene.continuity_warnings[0]}</span>
                    </div>
                  ) : null}
                </div>
              );
            })}
          </div>

          {/* Painel Completo de Edição, Supervisão, Reinterpretação e Prompt */}
          {selectedScene ? (
            <div className="space-y-5 rounded-xl border border-white/[0.1] bg-[#111114] p-5 lg:col-span-7">
              <div className="flex items-center justify-between border-b border-white/[0.08] pb-3.5">
                <div className="flex items-center gap-2">
                  <SlidersHorizontal className="h-4 w-4 text-[#D4A359]" />
                  <h2 className="text-sm font-semibold text-zinc-100">
                    Direção & Revisão — Cena {selectedScene.scene_number} (v{selectedScene.version})
                  </h2>
                </div>
                <button
                  onClick={() => setSelectedScene(null)}
                  className="rounded p-1 text-zinc-400 hover:bg-white/[0.06] cursor-pointer"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>

              {selectedScene.original_script_excerpt ? (
                <div className="rounded-lg border border-white/[0.06] bg-[#09090B] px-3 py-2.5">
                  <p className="font-mono text-[10px] uppercase tracking-wider text-zinc-500">
                    Trecho Original do Roteiro
                  </p>
                  <p className="mt-1 font-mono text-[11px] leading-relaxed text-zinc-400">
                    {selectedScene.original_script_excerpt}
                  </p>
                </div>
              ) : null}

              <form onSubmit={handleSaveScene} className="space-y-3.5">
                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <div>
                    <label className="block text-[11px] text-zinc-400">Título</label>
                    <input
                      value={selectedScene.title}
                      onChange={(e) =>
                        setSelectedScene({ ...selectedScene, title: e.target.value })
                      }
                      className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 text-xs text-zinc-100"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] text-zinc-400">Slugline</label>
                    <input
                      value={selectedScene.slugline}
                      onChange={(e) =>
                        setSelectedScene({ ...selectedScene, slugline: e.target.value })
                      }
                      className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 text-xs text-zinc-100"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
                  <div>
                    <label className="block text-[11px] text-zinc-400">Locação</label>
                    <input
                      value={selectedScene.location}
                      onChange={(e) =>
                        setSelectedScene({ ...selectedScene, location: e.target.value })
                      }
                      className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 text-xs text-zinc-100"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] text-zinc-400">Horário</label>
                    <input
                      value={selectedScene.time_of_day}
                      onChange={(e) =>
                        setSelectedScene({ ...selectedScene, time_of_day: e.target.value })
                      }
                      className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 text-xs text-zinc-100"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] text-zinc-400">Tom Emocional</label>
                    <input
                      value={selectedScene.emotional_tone}
                      onChange={(e) =>
                        setSelectedScene({ ...selectedScene, emotional_tone: e.target.value })
                      }
                      className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 text-xs text-zinc-100"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                  <div>
                    <label className="block text-[11px] text-zinc-400">Plano</label>
                    <input
                      value={selectedScene.shot_type}
                      onChange={(e) =>
                        setSelectedScene({ ...selectedScene, shot_type: e.target.value })
                      }
                      className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 font-mono text-xs text-zinc-100"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] text-zinc-400">Ângulo</label>
                    <input
                      value={selectedScene.camera_angle}
                      onChange={(e) =>
                        setSelectedScene({ ...selectedScene, camera_angle: e.target.value })
                      }
                      className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 text-xs text-zinc-100"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] text-zinc-400">Lente</label>
                    <input
                      value={selectedScene.lens}
                      onChange={(e) =>
                        setSelectedScene({ ...selectedScene, lens: e.target.value })
                      }
                      className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 text-xs text-zinc-100"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] text-zinc-400">Duração (s)</label>
                    <input
                      type="number"
                      min={2}
                      max={15}
                      value={selectedScene.duration_seconds}
                      onChange={(e) =>
                        setSelectedScene({
                          ...selectedScene,
                          duration_seconds: Number(e.target.value),
                        })
                      }
                      className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 font-mono text-xs text-zinc-100"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
                  <div>
                    <label className="block text-[11px] text-zinc-400">Enquadramento</label>
                    <input
                      value={selectedScene.framing}
                      onChange={(e) =>
                        setSelectedScene({ ...selectedScene, framing: e.target.value })
                      }
                      className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 text-xs text-zinc-100"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] text-zinc-400">Profundidade de Campo</label>
                    <input
                      value={selectedScene.depth_of_field}
                      onChange={(e) =>
                        setSelectedScene({ ...selectedScene, depth_of_field: e.target.value })
                      }
                      className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 text-xs text-zinc-100"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] text-zinc-400">Movimento de Câmera</label>
                    <input
                      value={selectedScene.camera_movement}
                      onChange={(e) =>
                        setSelectedScene({ ...selectedScene, camera_movement: e.target.value })
                      }
                      className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 text-xs text-zinc-100"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <div>
                    <label className="block text-[11px] text-zinc-400">Iluminação</label>
                    <input
                      value={selectedScene.lighting}
                      onChange={(e) =>
                        setSelectedScene({ ...selectedScene, lighting: e.target.value })
                      }
                      className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 text-xs text-zinc-100"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] text-zinc-400">
                      Temperatura & Paleta de Cor
                    </label>
                    <input
                      value={selectedScene.color_palette}
                      onChange={(e) =>
                        setSelectedScene({ ...selectedScene, color_palette: e.target.value })
                      }
                      placeholder={selectedScene.color_temperature || "Ex.: Cinza e âmbar"}
                      className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 text-xs text-zinc-100"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-[11px] text-zinc-400">Ação Principal</label>
                  <textarea
                    rows={2}
                    value={selectedScene.main_action}
                    onChange={(e) =>
                      setSelectedScene({ ...selectedScene, main_action: e.target.value })
                    }
                    className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] p-2.5 text-xs text-zinc-100"
                  />
                </div>

                <div>
                  <label className="block text-[11px] text-zinc-400">Descrição Visual & Composição</label>
                  <textarea
                    rows={2}
                    value={selectedScene.visual_description}
                    onChange={(e) =>
                      setSelectedScene({ ...selectedScene, visual_description: e.target.value })
                    }
                    className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] p-2.5 text-xs text-zinc-100"
                  />
                </div>

                {/* Supervisão Visual: Confirmados vs Indefinidos */}
                <div className="rounded-lg border border-white/[0.07] bg-[#0B0B0E] p-3">
                  <div className="flex items-center gap-1.5 text-[11px] font-medium text-zinc-200">
                    <ShieldCheck className="h-3.5 w-3.5 text-[#D4A359]" />
                    Supervisão Visual (Bíblia vs Inferências)
                  </div>
                  <div className="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-2 text-[11px]">
                    <div>
                      <p className="text-emerald-400/90">Confirmados ({selectedScene.confirmed_traits.length})</p>
                      {selectedScene.confirmed_traits.length === 0 ? (
                        <p className="text-zinc-500">Aprove personagens/ambientes nas Bíblias.</p>
                      ) : (
                        <ul className="mt-1 list-disc pl-4 text-zinc-300 space-y-0.5">
                          {selectedScene.confirmed_traits.map((t, i) => (
                            <li key={i}>{t}</li>
                          ))}
                        </ul>
                      )}
                    </div>
                    <div>
                      <p className="text-amber-300/90">A Definir ({selectedScene.undefined_traits.length})</p>
                      {selectedScene.undefined_traits.length === 0 ? (
                        <p className="text-zinc-500">Sem pendências de definição.</p>
                      ) : (
                        <ul className="mt-1 list-disc pl-4 text-zinc-400 space-y-0.5">
                          {selectedScene.undefined_traits.map((t, i) => (
                            <li key={i}>{t}</li>
                          ))}
                        </ul>
                      )}
                    </div>
                  </div>
                </div>

                {/* Ações de Edição e Aprovação */}
                <div className="flex flex-wrap items-center justify-between gap-2 border-t border-white/[0.08] pt-4">
                  <div className="flex flex-wrap items-center gap-2">
                    <Button type="submit" size="sm" variant="secondary" disabled={saving}>
                      <RefreshCw className="h-3.5 w-3.5" />
                      {saving ? "Salvando..." : "Salvar Alterações"}
                    </Button>
                    <Button
                      type="button"
                      size="sm"
                      onClick={() => handleApproval(selectedScene.id, "approve")}
                    >
                      <Check className="h-3.5 w-3.5" />
                      Aprovar
                    </Button>
                    <Button
                      type="button"
                      size="sm"
                      variant="danger"
                      onClick={() => handleApproval(selectedScene.id, "reject")}
                    >
                      <Ban className="h-3.5 w-3.5" />
                      Rejeitar
                    </Button>
                  </div>

                  {selectedScene.approval_status === "approved" ? (
                    <Button
                      type="button"
                      size="sm"
                      variant="secondary"
                      onClick={() => handlePrepareGeneration(selectedScene)}
                    >
                      <Cpu className="h-3.5 w-3.5 text-[#D4A359]" />
                      Preparar Geração
                    </Button>
                  ) : null}
                </div>
              </form>

              {/* Nova Interpretação de Cena via IA */}
              <div className="rounded-lg border border-white/[0.08] bg-[#0B0B0E] p-3.5">
                <p className="text-xs font-medium text-zinc-200">
                  Solicitar Nova Interpretação da Cena (IA)
                </p>
                <div className="mt-2 flex flex-col gap-2 sm:flex-row">
                  <input
                    value={guidance}
                    onChange={(e) => setGuidance(e.target.value)}
                    placeholder="Orientação opcional: ex. 'Usar lente 85mm e câmera estática intimista'"
                    className="flex-1 rounded-lg border border-white/10 bg-[#09090B] px-3 py-1.5 text-xs text-zinc-100"
                  />
                  <Button
                    type="button"
                    size="sm"
                    variant="secondary"
                    disabled={reinterpreting}
                    onClick={() => handleReinterpret(selectedScene.id)}
                  >
                    <Sparkles className="h-3.5 w-3.5 text-[#D4A359]" />
                    {reinterpreting ? "Interpretando..." : "Reinterpretar Cena"}
                  </Button>
                </div>
              </div>

              {/* Acordeão do Prompt Completo (Opcional para inspeção) */}
              <div className="rounded-lg border border-white/[0.08] bg-[#09090B]">
                <button
                  type="button"
                  onClick={() => setShowPrompt((v) => !v)}
                  className="flex w-full items-center justify-between px-4 py-2.5 text-left text-xs font-medium text-zinc-300 hover:text-zinc-100 cursor-pointer"
                >
                  <span>Visualizar Prompt Completo (Formato Universal Estruturado)</span>
                  {showPrompt ? (
                    <ChevronUp className="h-4 w-4" />
                  ) : (
                    <ChevronDown className="h-4 w-4" />
                  )}
                </button>
                {showPrompt ? (
                  <div className="space-y-2 border-t border-white/[0.06] p-4 font-mono text-[11px] text-zinc-300">
                    {selectedScene.structured_prompt ? (
                      Object.entries(selectedScene.structured_prompt).map(([key, val]) => (
                        <div key={key}>
                          <span className="uppercase text-[#D4A359]">{key}: </span>
                          <span className="whitespace-pre-wrap text-zinc-300">{val}</span>
                        </div>
                      ))
                    ) : (
                      <pre className="whitespace-pre-wrap">
                        {selectedScene.compiled_prompt || "Prompt ainda não compilado."}
                      </pre>
                    )}
                  </div>
                ) : null}
              </div>
            </div>
          ) : null}
        </div>
      )}
    </div>
  );
}
