"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Check, Plus, Trash2, Users } from "lucide-react";
import { useStudio } from "@/components/layout/StudioContext";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import { Modal } from "@/components/ui/Modal";
import { SectionHeader } from "@/components/ui/SectionHeader";
import { studioApi } from "@/services/api";
import type { CharacterItem } from "@/types/studio";

export function CharactersView() {
  const { activeProject, activeProjectId } = useStudio();
  const [characters, setCharacters] = useState<CharacterItem[]>([]);
  const [modalOpen, setModalOpen] = useState(false);
  const [name, setName] = useState("");
  const [role, setRole] = useState("");
  const [apparentAge, setApparentAge] = useState("");
  const [physical, setPhysical] = useState("");
  const [hair, setHair] = useState("");
  const [wardrobe, setWardrobe] = useState("");
  const [accessories, setAccessories] = useState("");

  const load = useCallback(async () => {
    if (!activeProjectId) {
      setCharacters([]);
      return;
    }
    const list = await studioApi.listCharacters(activeProjectId);
    setCharacters(list);
  }, [activeProjectId]);

  useEffect(() => {
    void load();
  }, [load]);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    if (!activeProjectId || !name.trim()) return;
    await studioApi.createCharacter({
      project_id: activeProjectId,
      name: name.trim(),
      role: role.trim() || undefined,
      apparent_age: apparentAge.trim() || undefined,
      physical_description: physical.trim(),
      hair_description: hair.trim() || undefined,
      wardrobe: wardrobe.trim() || undefined,
      accessories: accessories.trim() || undefined,
    });
    setName("");
    setRole("");
    setApparentAge("");
    setPhysical("");
    setHair("");
    setWardrobe("");
    setAccessories("");
    setModalOpen(false);
    await load();
  }

  async function toggleApprove(c: CharacterItem) {
    await studioApi.updateCharacter(c.id, { is_approved: !c.is_approved });
    await load();
  }

  async function handleDelete(id: string) {
    await studioApi.deleteCharacter(id);
    await load();
  }

  return (
    <div className="space-y-6">
      <SectionHeader
        eyebrow="Character Bible · Skill visual-continuity"
        title="Personagens"
        description={
          activeProject
            ? `Identidade visual permanente de personagens em "${activeProject.title}". Personagens aprovados funcionam como fonte de verdade.`
            : "Selecione um projeto para gerenciar a Character Bible."
        }
        actions={
          activeProjectId ? (
            <Button onClick={() => setModalOpen(true)}>
              <Plus className="h-4 w-4" />
              Novo Personagem
            </Button>
          ) : null
        }
      />

      {!activeProjectId || characters.length === 0 ? (
        <EmptyState
          icon={Users}
          title="Nenhum personagem na Character Bible"
          description="Cadastre personagens manualmente ou execute a análise de um roteiro para extraí-los automaticamente."
          action={
            activeProjectId ? (
              <Button size="sm" onClick={() => setModalOpen(true)}>
                <Plus className="h-3.5 w-3.5" />
                Cadastrar Personagem
              </Button>
            ) : undefined
          }
        />
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {characters.map((c) => (
            <div
              key={c.id}
              className="flex flex-col justify-between rounded-xl border border-white/[0.08] bg-[#111114] p-5"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <h3 className="text-base font-semibold text-zinc-100">{c.name}</h3>
                    <p className="text-xs text-zinc-400">
                      {[c.role, c.apparent_age].filter(Boolean).join(" · ") || "Sem papel definido"}
                    </p>
                  </div>
                  <Badge tone={c.is_approved ? "green" : "amber"}>
                    {c.is_approved ? "Fonte de Verdade" : "Rascunho"}
                  </Badge>
                </div>

                <dl className="mt-4 space-y-2 text-xs">
                  <div>
                    <dt className="text-zinc-500">Características físicas</dt>
                    <dd className="text-zinc-300">{c.physical_description || "Não informado"}</dd>
                  </div>
                  {c.hair_description ? (
                    <div>
                      <dt className="text-zinc-500">Cabelo</dt>
                      <dd className="text-zinc-300">{c.hair_description}</dd>
                    </div>
                  ) : null}
                  {c.wardrobe ? (
                    <div>
                      <dt className="text-zinc-500">Vestuário canônico</dt>
                      <dd className="text-zinc-300">{c.wardrobe}</dd>
                    </div>
                  ) : null}
                  {c.accessories ? (
                    <div>
                      <dt className="text-zinc-500">Acessórios</dt>
                      <dd className="text-zinc-300">{c.accessories}</dd>
                    </div>
                  ) : null}
                </dl>
              </div>

              <div className="mt-4 flex items-center justify-between border-t border-white/[0.06] pt-3">
                <span className="font-mono text-[11px] text-zinc-500">v{c.version}</span>
                <div className="flex items-center gap-2">
                  <Button size="sm" variant="secondary" onClick={() => toggleApprove(c)}>
                    <Check className="h-3.5 w-3.5" />
                    {c.is_approved ? "Reabrir" : "Aprovar Bíblia"}
                  </Button>
                  <button
                    onClick={() => handleDelete(c.id)}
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
        title="Novo Personagem na Bíblia"
        subtitle="Estabeleça traços permanentes para preservar identidade entre cenas."
      >
        <form onSubmit={handleCreate} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs text-zinc-300">Nome *</label>
              <input
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-1.5 text-sm text-zinc-100"
              />
            </div>
            <div>
              <label className="block text-xs text-zinc-300">Idade Aparente</label>
              <input
                value={apparentAge}
                onChange={(e) => setApparentAge(e.target.value)}
                placeholder="Ex.: 32 anos"
                className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-1.5 text-sm text-zinc-100"
              />
            </div>
          </div>
          <div>
            <label className="block text-xs text-zinc-300">Papel Narrativo</label>
            <input
              value={role}
              onChange={(e) => setRole(e.target.value)}
              className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-1.5 text-sm text-zinc-100"
            />
          </div>
          <div>
            <label className="block text-xs text-zinc-300">Características Físicas</label>
            <textarea
              rows={2}
              value={physical}
              onChange={(e) => setPhysical(e.target.value)}
              className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] p-2.5 text-xs text-zinc-100"
            />
          </div>
          <div>
            <label className="block text-xs text-zinc-300">Cabelo</label>
            <input
              value={hair}
              onChange={(e) => setHair(e.target.value)}
              className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-1.5 text-sm text-zinc-100"
            />
          </div>
          <div>
            <label className="block text-xs text-zinc-300">Vestuário Canônico</label>
            <input
              value={wardrobe}
              onChange={(e) => setWardrobe(e.target.value)}
              className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-1.5 text-sm text-zinc-100"
            />
          </div>
          <div>
            <label className="block text-xs text-zinc-300">Acessórios</label>
            <input
              value={accessories}
              onChange={(e) => setAccessories(e.target.value)}
              className="mt-1 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-1.5 text-sm text-zinc-100"
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <Button type="button" variant="ghost" onClick={() => setModalOpen(false)}>
              Cancelar
            </Button>
            <Button type="submit">Salvar Personagem</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
