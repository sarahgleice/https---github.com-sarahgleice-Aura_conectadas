"use client";

import React, { useEffect, useState } from "react";
import { Film, Image as ImageIcon, Library } from "lucide-react";
import { useStudio } from "@/components/layout/StudioContext";
import { Badge } from "@/components/ui/Badge";
import { EmptyState } from "@/components/ui/EmptyState";
import { SectionHeader } from "@/components/ui/SectionHeader";
import { studioApi } from "@/services/api";
import type { GeneratedAssetItem, VisualReferenceItem } from "@/types/studio";

export function LibraryView() {
  const { activeProjectId } = useStudio();
  const [assets, setAssets] = useState<GeneratedAssetItem[]>([]);
  const [references, setReferences] = useState<VisualReferenceItem[]>([]);

  useEffect(() => {
    Promise.all([
      studioApi.listLibraryAssets(activeProjectId || undefined),
      studioApi.listReferences(activeProjectId || undefined),
    ])
      .then(([a, r]) => {
        setAssets(a);
        setReferences(r);
      })
      .catch(() => {
        setAssets([]);
        setReferences([]);
      });
  }, [activeProjectId]);

  return (
    <div className="space-y-8">
      <SectionHeader
        eyebrow="Acervo Audiovisual"
        title="Biblioteca"
        description="Vídeos gerados, arquivos exportados e referências visuais aprovadas armazenadas no projeto."
      />

      <section className="space-y-3">
        <h2 className="text-sm font-semibold text-zinc-100">
          Vídeos Produzidos ({assets.length})
        </h2>
        {assets.length === 0 ? (
          <EmptyState
            icon={Film}
            title="Nenhum vídeo gerado até o momento"
            description="O IRA FLOW não exibe vídeos fictícios. Assim que um provedor de vídeo for ativado e finalizar um job, os clipes MP4 aparecerão aqui com metadados e controle de versão."
          />
        ) : (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
            {assets.map((asset) => (
              <div
                key={asset.id}
                className="rounded-xl border border-white/[0.08] bg-[#111114] p-4"
              >
                <div className="flex items-center justify-between">
                  <Badge tone="green">{asset.asset_type}</Badge>
                  <span className="font-mono text-[11px] text-zinc-500">
                    {asset.resolution || "720p"}
                  </span>
                </div>
                <p className="mt-2 truncate font-mono text-xs text-zinc-200">{asset.file_path}</p>
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="space-y-3">
        <h2 className="text-sm font-semibold text-zinc-100">
          Referências Visuais Aprovadas ({references.length})
        </h2>
        {references.length === 0 ? (
          <EmptyState
            icon={Library}
            title="Nenhuma referência visual cadastrada"
            description="Referências visuais aprovadas servirão como fonte de verdade para image-to-video e consistência entre cenas."
          />
        ) : (
          <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
            {references.map((ref) => (
              <div
                key={ref.id}
                className="flex items-start gap-3 rounded-xl border border-white/[0.08] bg-[#111114] p-4"
              >
                <ImageIcon className="mt-0.5 h-4 w-4 text-[#D4A359]" />
                <div>
                  <p className="text-sm font-medium text-zinc-100">{ref.title}</p>
                  <p className="mt-1 text-xs text-zinc-400">{ref.description}</p>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
