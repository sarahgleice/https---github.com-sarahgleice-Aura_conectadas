"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  AlertCircle,
  CheckCircle2,
  Clock,
  FileText,
  Loader2,
  Play,
  Plus,
  RefreshCw,
  Sparkles,
} from "lucide-react";
import { ProductionStepper } from "@/components/layout/ProductionStepper";
import { useStudio } from "@/components/layout/StudioContext";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import { SectionHeader } from "@/components/ui/SectionHeader";
import { StatusBanner } from "@/components/ui/StatusBanner";
import { ApiError, studioApi } from "@/services/api";
import type { AnalysisRun, ModelsCatalog, ScriptItem } from "@/types/studio";

export function ScriptsView() {
  const router = useRouter();
  const { activeProject, activeProjectId, systemStatus } = useStudio();
  const [scripts, setScripts] = useState<ScriptItem[]>([]);
  const [modelsCatalog, setModelsCatalog] = useState<ModelsCatalog | null>(null);
  const [selectedModel, setSelectedModel] = useState<string>("");
  const [title, setTitle] = useState("");
  const [language, setLanguage] = useState("pt-BR");
  const [rawContent, setRawContent] = useState("");
  const [saving, setSaving] = useState(false);
  const [activeRun, setActiveRun] = useState<AnalysisRun | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadScripts = useCallback(async () => {
    if (!activeProjectId) {
      setScripts([]);
      return;
    }
    try {
      const list = await studioApi.listScripts(activeProjectId);
      setScripts(list);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao carregar roteiros.");
    }
  }, [activeProjectId]);

  useEffect(() => {
    void loadScripts();
  }, [loadScripts]);

  useEffect(() => {
    studioApi
      .getModelsCatalog()
      .then((cat) => setModelsCatalog(cat))
      .catch(() => setModelsCatalog(null));
  }, []);

  // Polling em tempo real enquanto a análise assíncrona estiver em andamento
  useEffect(() => {
    if (!activeRun || (activeRun.status !== "queued" && activeRun.status !== "running")) {
      return;
    }

    const timer = window.setInterval(async () => {
      try {
        const updated = await studioApi.getAnalysisRun(activeRun.id);
        setActiveRun(updated);
        if (updated.status === "completed" || updated.status === "failed") {
          window.clearInterval(timer);
          if (updated.status === "failed" && updated.error_message) {
            setError(updated.error_message);
          }
          await loadScripts();
        }
      } catch {
        window.clearInterval(timer);
      }
    }, 900);

    return () => window.clearInterval(timer);
  }, [activeRun, loadScripts]);

  async function handleSaveScript(e: React.FormEvent) {
    e.preventDefault();
    if (!activeProjectId || !title.trim() || rawContent.trim().length < 20) return;
    setSaving(true);
    setError(null);
    try {
      await studioApi.createScript({
        project_id: activeProjectId,
        title: title.trim(),
        language,
        raw_content: rawContent.trim(),
      });
      setTitle("");
      setRawContent("");
      await loadScripts();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao salvar roteiro.");
    } finally {
      setSaving(false);
    }
  }

  async function handleAnalyze(scriptId: string) {
    setError(null);
    try {
      const run = await studioApi.analyzeScriptAsync(scriptId, {
        model_override: selectedModel || undefined,
        replace_existing_scenes: true,
      });
      setActiveRun(run);
      await loadScripts();
    } catch (err) {
      if (err instanceof ApiError && err.code === "OPENROUTER_NOT_CONFIGURED") {
        setError(err.message);
      } else {
        setError(err instanceof Error ? err.message : "Falha ao iniciar análise do roteiro.");
      }
      await loadScripts();
    }
  }

  const isPipelineRunning =
    activeRun?.status === "queued" || activeRun?.status === "running";

  return (
    <div className="space-y-6">
      <ProductionStepper activeStep={isPipelineRunning ? "analysis" : "script"} />

      <SectionHeader
        eyebrow="Roteiro & Pipeline de Agentes"
        title="Roteiro e Análise Cinematográfica"
        description={
          activeProject
            ? `Projeto ativo: ${activeProject.title}. Envie o roteiro para interpretação narrativa, direção criativa, bíblias visuais e decupagem técnica.`
            : "Selecione ou crie um projeto para cadastrar roteiros."
        }
      />

      {!activeProjectId ? (
        <EmptyState
          icon={FileText}
          title="Nenhum projeto selecionado"
          description="Crie um projeto primeiro em 'Meus projetos' para vincular e versionar roteiros."
        />
      ) : (
        <>
          {systemStatus && !systemStatus.openrouter_configured ? (
            <StatusBanner
              tone="warning"
              title="OpenRouter API Key Pendente"
              message="Você pode salvar e versionar seus roteiros agora. Para acionar o pipeline real dos 6 agentes via OpenRouter, configure OPENROUTER_API_KEY no arquivo .env."
            />
          ) : null}

          {error ? (
            <StatusBanner
              tone="error"
              title="Falha na Execução"
              message={error}
              action={
                activeRun?.script_id ? (
                  <Button
                    size="sm"
                    variant="secondary"
                    onClick={() => handleAnalyze(activeRun.script_id)}
                  >
                    <RefreshCw className="h-3.5 w-3.5" />
                    Tentar Novamente
                  </Button>
                ) : undefined
              }
            />
          ) : null}

          {/* Monitor de Pipeline em Tempo Real */}
          {activeRun ? (
            <section className="rounded-xl border border-white/[0.1] bg-[#111114] p-5">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <div className="flex items-center gap-2.5">
                    <span className="font-mono text-[11px] uppercase tracking-wider text-[#D4A359]">
                      Orquestração de Agentes
                    </span>
                    <Badge
                      tone={
                        activeRun.status === "completed"
                          ? "green"
                          : activeRun.status === "failed"
                            ? "red"
                            : "amber"
                      }
                    >
                      {activeRun.status === "completed"
                        ? "Concluído"
                        : activeRun.status === "failed"
                          ? "Falhou"
                          : `Em execução: ${activeRun.current_agent}`}
                    </Badge>
                  </div>
                  <p className="mt-1 text-xs text-zinc-400">
                    Modelo:{" "}
                    <span className="font-mono text-zinc-200">
                      {activeRun.model_used || activeRun.model_requested}
                    </span>
                    {activeRun.total_tokens > 0
                      ? ` · ${activeRun.total_tokens} tokens consumidos`
                      : ""}
                  </p>
                </div>

                {activeRun.status === "completed" ? (
                  <div className="flex flex-wrap gap-2">
                    <Link href={`/projects/${activeProjectId}`}>
                      <Button size="sm" variant="secondary">
                        Direção Criativa
                      </Button>
                    </Link>
                    <Link href="/characters">
                      <Button size="sm" variant="secondary">
                        Bíblias Visuais
                      </Button>
                    </Link>
                    <Button size="sm" onClick={() => router.push("/storyboard")}>
                      Abrir Storyboard
                    </Button>
                  </div>
                ) : null}
              </div>

              {/* Barra de Progresso */}
              <div className="mt-4 h-1.5 w-full overflow-hidden rounded-full bg-zinc-900">
                <div
                  className={`h-full transition-all duration-300 ${
                    activeRun.status === "failed" ? "bg-red-500" : "bg-[#D4A359]"
                  }`}
                  style={{ width: `${activeRun.progress_percent}%` }}
                />
              </div>

              {/* Etapas dos 6 Agentes */}
              <div className="mt-4 grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
                {activeRun.stages.map((st, idx) => (
                  <div
                    key={st.stage}
                    className={`rounded-lg border px-3.5 py-2.5 text-xs ${
                      st.status === "running"
                        ? "border-[#D4A359]/50 bg-[#D4A359]/10"
                        : st.status === "completed"
                          ? "border-emerald-500/25 bg-emerald-950/15"
                          : "border-white/[0.06] bg-[#0B0B0E]"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-medium text-zinc-100">
                        0{idx + 1}. {st.agent}
                      </span>
                      {st.status === "running" ? (
                        <Loader2 className="h-3.5 w-3.5 animate-spin text-[#D4A359]" />
                      ) : st.status === "completed" ? (
                        <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                      ) : st.status === "failed" ? (
                        <AlertCircle className="h-3.5 w-3.5 text-red-400" />
                      ) : (
                        <Clock className="h-3.5 w-3.5 text-zinc-600" />
                      )}
                    </div>
                    <p className="mt-1 text-[11px] text-zinc-400">{st.label}</p>
                    {st.summary ? (
                      <p className="mt-1 text-[11px] text-zinc-300">{st.summary}</p>
                    ) : null}
                    {st.latency_ms ? (
                      <p className="mt-1 font-mono text-[10px] text-zinc-500">
                        {st.latency_ms} ms {st.tokens ? `· ${st.tokens} tok` : ""}
                      </p>
                    ) : null}
                  </div>
                ))}
              </div>
            </section>
          ) : null}

          {/* Formulário de Novo Roteiro */}
          <form
            onSubmit={handleSaveScript}
            className="space-y-4 rounded-xl border border-white/[0.08] bg-[#111114] p-5"
          >
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <div className="sm:col-span-2">
                <label className="block text-xs font-medium text-zinc-300">
                  Título do Roteiro *
                </label>
                <input
                  required
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="Ex.: Tratamento Piloto — A Travessia"
                  className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-2 text-sm text-zinc-100 outline-none focus:border-[#D4A359]"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-zinc-300">Idioma</label>
                <select
                  value={language}
                  onChange={(e) => setLanguage(e.target.value)}
                  className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-2 text-sm text-zinc-100 outline-none focus:border-[#D4A359]"
                >
                  <option value="pt-BR">Português (pt-BR)</option>
                  <option value="en-US">Inglês (en-US)</option>
                  <option value="es">Espanhol (es)</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-zinc-300">
                Texto do Roteiro (mínimo 20 caracteres) *
              </label>
              <textarea
                required
                minLength={20}
                rows={7}
                value={rawContent}
                onChange={(e) => setRawContent(e.target.value)}
                placeholder={`EXT. CAIS DO PORTO - NOITE\n\nChove fino sob a luz âmbar de um único poste. CLARA (30), casaco de lã cinza escuro, segura uma carta molhada enquanto aguarda a última balsa...`}
                className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#09090B] p-3 font-mono text-xs leading-relaxed text-zinc-100 outline-none focus:border-[#D4A359]"
              />
            </div>

            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div className="flex items-center gap-2">
                <label className="text-[11px] text-zinc-400">Modelo IA:</label>
                <select
                  value={selectedModel}
                  onChange={(e) => setSelectedModel(e.target.value)}
                  className="rounded-lg border border-white/10 bg-[#09090B] px-2.5 py-1.5 font-mono text-[11px] text-zinc-200 outline-none focus:border-[#D4A359]"
                >
                  <option value="">
                    Padrão ({modelsCatalog?.default_model ?? systemStatus?.openrouter_default_model ?? "env"})
                  </option>
                  {(modelsCatalog?.available_models ?? []).map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.id}
                    </option>
                  ))}
                </select>
              </div>

              <Button type="submit" disabled={saving || rawContent.trim().length < 20}>
                <Plus className="h-4 w-4" />
                {saving ? "Salvando..." : "Salvar Roteiro"}
              </Button>
            </div>
          </form>

          {/* Roteiros Salvos */}
          <section className="space-y-3">
            <h2 className="text-sm font-semibold text-zinc-100">
              Roteiros Salvos ({scripts.length})
            </h2>
            {scripts.length === 0 ? (
              <EmptyState
                icon={FileText}
                title="Nenhum roteiro neste projeto"
                description="Cole ou escreva seu roteiro acima para armazená-lo e iniciar a análise pelos 6 agentes."
              />
            ) : (
              <div className="space-y-3">
                {scripts.map((script) => (
                  <div
                    key={script.id}
                    className="rounded-xl border border-white/[0.08] bg-[#111114] p-5"
                  >
                    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                      <div>
                        <div className="flex items-center gap-2.5">
                          <h3 className="text-sm font-semibold text-zinc-100">{script.title}</h3>
                          <Badge tone="neutral">v{script.version}</Badge>
                          <Badge
                            tone={
                              script.status === "analyzed"
                                ? "green"
                                : script.status === "failed"
                                  ? "red"
                                  : "amber"
                            }
                          >
                            {script.status}
                          </Badge>
                        </div>
                        {script.model_used ? (
                          <p className="mt-1 font-mono text-[11px] text-zinc-500">
                            Último modelo: {script.model_used}
                          </p>
                        ) : null}
                      </div>

                      <div className="flex items-center gap-2">
                        {script.status === "analyzed" ? (
                          <Button
                            size="sm"
                            variant="secondary"
                            onClick={() => router.push("/storyboard")}
                          >
                            Ver Storyboard
                          </Button>
                        ) : null}
                        <Button
                          size="sm"
                          disabled={isPipelineRunning}
                          onClick={() => handleAnalyze(script.id)}
                        >
                          {isPipelineRunning ? (
                            <>
                              <RefreshCw className="h-3.5 w-3.5 animate-spin" />
                              Processando...
                            </>
                          ) : script.status === "failed" || script.status === "analyzed" ? (
                            <>
                              <Sparkles className="h-3.5 w-3.5" />
                              Reprocessar Análise
                            </>
                          ) : (
                            <>
                              <Play className="h-3.5 w-3.5" />
                              Analisar e Planejar Cenas
                            </>
                          )}
                        </Button>
                      </div>
                    </div>

                    {script.last_error ? (
                      <div className="mt-3 rounded-lg border border-red-500/30 bg-red-950/30 px-3 py-2 text-xs text-red-200">
                        Último erro: {script.last_error}
                      </div>
                    ) : null}

                    <p className="mt-3 line-clamp-3 font-mono text-xs leading-relaxed text-zinc-400">
                      {script.raw_content}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </section>
        </>
      )}
    </div>
  );
}
