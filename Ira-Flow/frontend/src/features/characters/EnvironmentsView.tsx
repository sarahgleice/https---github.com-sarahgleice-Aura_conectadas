"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Check, MapPin, Plus, Trash2 } from "lucide-react";
import { useStudio } from "@/components/layout/StudioContext";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import { Modal } from "@/components/ui/Modal";
import { SectionHeader } from "@/components/ui/SectionHeader";
import { studioApi } from "@/services/api";
import type { EnvironmentItem } from "@/types/studio";

export function EnvironmentsView() {
  const { activeProject, activeProjectId } = useStudio();
  const [environments, setEnvironments] = useState<EnvironmentItem[]>([]);
  const [modalOpen, setModalOpen] = useState(false);
  const [name, setName] = useState("");
  const [locationType, setLocationType] = useState("INT");
  const [description, setDescription] = useState("");
  const [keyProps, setKeyProps] = useState("");
  const [lightingNotes, setLightingNotes] = useState("");
  const [timeOfDay, setTimeOfDay] = useState("Noite");

  const load = useCallback(async () => {
    if (!activeProjectId) {
      setEnvironments([]);
      return;
    }
    const list = await studioApi.listEnvironments(activeProjectId);
    setEnvironments(list);
  }, [activeProjectId]);

  useEffect(() => {
    void load();
  }, [load]);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    if (!activeProjectId || !name.trim()) return;
    await studioApi.createEnvironment({
      project_id: activeProjectId,
      name: name.trim(),
      location_type: locationType,
      description: description.trim(),
      key_props: keyProps.trim() || undefined,
      lighting_notes: lightingNotes.trim() || undefined,
      time_of_day: timeOfDay.trim() || undefined,
    });
    setName("");
    setDescription("");
    setKeyProps("");
    setLightingNotes("");
    setModalOpen(false);
    await load();
  }

  async function toggleApprove(env: EnvironmentItem) {
    await studioApi.updateEnvironment(env.id, { is_approved: !env.is_approved });
    await load();
  }

  async function handleDelete(id: string) {
    await studioApi.deleteEnvironment(id);
    await load();
  }

  return (
    <div className="space-y-6">
      <SectionHeader
        eyebrow="Environment Bible · Skill visual-continuity"
        title="Ambientes"
        description={
          activeProject
            ? `Locações, arquitetura, objetos-chave, iluminação e clima de "${activeProject.title}".`
            : "Selecione um projeto para gerenciar a Environment Bible."
        }
        actions={
          activeProjectId ? (
            <Button onClick={() => setModalOpen(true)}>
              <Plus className="h-4 w-4" />
              Novo Ambiente
            </Button>
          ) : null
        }
      />

      {!activeProjectId || environments.length === 0 ? (
        <EmptyState
          icon={MapPin}
          title="Nenhum ambiente cadastrado"
          description="Cadastre locações manualmente ou analise um roteiro para popular a Environment Bible."
          action={
            activeProjectId ? (
              <Button size="sm" onClick={() => setModalOpen(true)}>
                <Plus className="h-3.5 w-3.5" />
                Cadastrar Ambiente
              </Button>
            ) : undefined
          }
        />
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {environments.map((env) => (
            <div
              key={env.id}
              className="flex flex-col justify-between rounded-xl border border-white/[0.08] bg-[#111114] p-5"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-xs text-[#D4A359]">{env.location_type}</span>
                      <h3 className="text-base font-semibold text-zinc-100">{env.name}</h3>
                    </div>
                    <p className="mt-0.5 text-xs text-zinc-400">
                      {[env.time_of_day, env.weather_atmosphere].filter(Boolean).join(" · ") ||
                        "Condições não definidas"}
                    </p>
                  </div>
                  <Badge tone={env.is_approved ? "green" : "amber"}>
                    {env.is_approved ? "Fonte de Verdade" : "Rascunho"}
                  </Badge>
                </div>

                <dl className="mt-4 space-y-2 text-xs">
                  <div>
                    <dt className="text-zinc-500">Descrição espacial</dt>
                    <dd className="text-zinc-300">{env.description || "Não informado"}</dd>
                  </div>
                  {env.key_props ? (
                    <div>
                      <dt className="text-zinc-500">Objetos-chave (Props)</dt>
                      <dd className="text-zinc-300">{env.key_props}</dd>
                    </div>
                  ) : null}
                  {env.lighting_notes ? (
                    <div>
                      <dt className="text-zinc-500">Iluminação base</dt>
                      <dd className="text-zinc-300">{env.lighting_notes}</dd>
                    </div>
                  ) : null}
                </dl>
              </div>

              <div className="mt-4 flex items-center justify-between border-t border-white/[0.06] pt-3">
                <span className="font-mono text-[11px] text-zinc-500">v{env.version}</span>
                <div className="flex items-center gap-2">
                  <Button size="sm" variant="secondary" onClick={() => toggleApprove(env)}>
                    <Check className="h-3.5 w-3.5" />
                    {env.is_approved ? "Reabrir" : "Aprovar Bíblia"}
                  </Button>
                  <button
                    onClick={() => handleDelete(env.id)}
                    className="rounded-lg p-1.5 text-zinc-500 hover:bg-red-950/50 hover:text-red-300 cursor-pointer"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      <Modal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        title="Novo Ambiente na Bíblia"
        subtitle="Defina geometria, objetos fixos, horário e iluminação."
      >
        <form onSubmit={handleCreate} className="space-y-3">
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs text-zinc-300">Tipo</label>
              <select
                value={locationType}
                onChange={(e) => setLocationType(e.target.value)}
                className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-1.5 text-sm text-zinc-100"
              >
                <option value="INT">INT</option>
                <option value="EXT">EXT</option>
                <option value="INT/EXT">INT/EXT</option>
              </select>
            </div>
            <div className="col-span-2">
              <label className="block text-xs text-zinc-300">Nome *</label>
              <input
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-1.5 text-sm text-zinc-100"
              />
            </div>
          </div>
          <div>
            <label className="block text-xs text-zinc-300">Descrição Espacial</label>
            <textarea
              rows={2}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] p-2.5 text-xs text-zinc-100"
            />
          </div>
          <div>
            <label className="block text-xs text-zinc-300">Objetos-chave (Props)</label>
            <input
              value={keyProps}
              onChange={(e) => setKeyProps(e.target.value)}
              className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-1.5 text-sm text-zinc-100"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs text-zinc-300">Horário</label>
              <input
                value={timeOfDay}
                onChange={(e) => setTimeOfDay(e.target.value)}
                className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-1.5 text-sm text-zinc-100"
              />
            </div>
            <div>
              <label className="block text-xs text-zinc-300">Iluminação Base</label>
              <input
                value={lightingNotes}
                onChange={(e) => setLightingNotes(e.target.value)}
                className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-1.5 text-sm text-zinc-100"
              />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <Button type="button" variant="ghost" onClick={() => setModalOpen(false)}>
              Cancelar
            </Button>
            <Button type="submit">Salvar Ambiente</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
