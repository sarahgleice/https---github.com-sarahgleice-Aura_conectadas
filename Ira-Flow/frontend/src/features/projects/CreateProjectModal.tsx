"use client";

import React, { useState } from "react";
import { Button } from "@/components/ui/Button";
import { Modal } from "@/components/ui/Modal";
import { studioApi } from "@/services/api";
import type { Project } from "@/types/studio";

export function CreateProjectModal({
  open,
  onClose,
  onCreated,
}: {
  open: boolean;
  onClose: () => void;
  onCreated: (project: Project) => void;
}) {
  const [title, setTitle] = useState("");
  const [genre, setGenre] = useState("");
  const [visualStyle, setVisualStyle] = useState("Realismo cinematográfico 35mm");
  const [aspectRatio, setAspectRatio] = useState("16:9");
  const [logline, setLogline] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!title.trim()) return;
    setSubmitting(true);
    setError(null);
    try {
      const created = await studioApi.createProject({
        title: title.trim(),
        genre: genre.trim() || undefined,
        visual_style: visualStyle.trim() || "Realismo cinematográfico 35mm",
        aspect_ratio: aspectRatio,
        logline: logline.trim() || undefined,
      });
      setTitle("");
      setGenre("");
      setLogline("");
      onCreated(created);
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro ao criar projeto.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <Modal
      open={open}
      onClose={onClose}
      title="Novo Projeto Audiovisual"
      subtitle="Cria a estrutura local, memória visual (ProjectMemory) e diretórios de produção."
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        {error ? (
          <div className="rounded-lg border border-red-500/30 bg-red-950/40 px-3 py-2 text-xs text-red-200">
            {error}
          </div>
        ) : null}

        <div>
          <label className="block text-xs font-medium text-zinc-300">Título do Projeto *</label>
          <input
            required
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Ex.: A Última Balsa"
            className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-2 text-sm text-zinc-100 outline-none focus:border-[#D4A359]"
          />
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label className="block text-xs font-medium text-zinc-300">Gênero</label>
            <input
              value={genre}
              onChange={(e) => setGenre(e.target.value)}
              placeholder="Drama, Ficção, Thriller..."
              className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-2 text-sm text-zinc-100 outline-none focus:border-[#D4A359]"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-zinc-300">Aspect Ratio</label>
            <select
              value={aspectRatio}
              onChange={(e) => setAspectRatio(e.target.value)}
              className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-2 text-sm text-zinc-100 outline-none focus:border-[#D4A359]"
            >
              <option value="16:9">16:9 (Widescreen)</option>
              <option value="2.39:1">2.39:1 (Scope / Anamórfico)</option>
              <option value="9:16">9:16 (Vertical)</option>
              <option value="4:3">4:3 (Acadêmico)</option>
            </select>
          </div>
        </div>

        <div>
          <label className="block text-xs font-medium text-zinc-300">Direção Estética Base</label>
          <input
            value={visualStyle}
            onChange={(e) => setVisualStyle(e.target.value)}
            className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-2 text-sm text-zinc-100 outline-none focus:border-[#D4A359]"
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-zinc-300">Logline (Opcional)</label>
          <textarea
            rows={2}
            value={logline}
            onChange={(e) => setLogline(e.target.value)}
            placeholder="Resumo em uma ou duas frases da premissa narrativa..."
            className="mt-1.5 w-full rounded-lg border border-white/10 bg-[#09090B] px-3 py-2 text-sm text-zinc-100 outline-none focus:border-[#D4A359]"
          />
        </div>

        <div className="flex justify-end gap-2 pt-2">
          <Button type="button" variant="ghost" onClick={onClose}>
            Cancelar
          </Button>
          <Button type="submit" disabled={submitting}>
            {submitting ? "Criando..." : "Criar Projeto"}
          </Button>
        </div>
      </form>
    </Modal>
  );
}
