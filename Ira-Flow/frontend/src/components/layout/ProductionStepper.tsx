"use client";

import React from "react";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { useStudio } from "@/components/layout/StudioContext";

export function ProductionStepper({
  activeStep,
}: {
  activeStep:
    | "project"
    | "script"
    | "analysis"
    | "creative"
    | "bibles"
    | "storyboard"
    | "approval";
}) {
  const { activeProjectId } = useStudio();

  const steps = [
    { key: "project", label: "Projeto", href: "/projects" },
    { key: "script", label: "Roteiro", href: "/scripts" },
    { key: "analysis", label: "Análise", href: "/scripts" },
    {
      key: "creative",
      label: "Direção Criativa",
      href: activeProjectId ? `/projects/${activeProjectId}` : "/projects",
    },
    { key: "bibles", label: "Personagens & Ambientes", href: "/characters" },
    { key: "storyboard", label: "Storyboard & Revisão", href: "/storyboard" },
    { key: "approval", label: "Aprovação", href: "/generations" },
  ];

  const activeIdx = steps.findIndex((s) => s.key === activeStep);

  return (
    <div className="flex flex-wrap items-center gap-1.5 rounded-xl border border-white/[0.07] bg-[#111114] px-4 py-2.5 text-[11px]">
      {steps.map((step, idx) => {
        const isCurrent = step.key === activeStep;
        const isPast = idx < activeIdx;

        return (
          <React.Fragment key={step.key}>
            <Link
              href={step.href}
              className={`rounded-md px-2 py-1 font-medium transition-colors ${
                isCurrent
                  ? "bg-[#D4A359]/15 text-[#E5BC7A] border border-[#D4A359]/30"
                  : isPast
                    ? "text-zinc-200 hover:bg-white/[0.05]"
                    : "text-zinc-500 hover:text-zinc-300"
              }`}
            >
              {idx + 1}. {step.label}
            </Link>
            {idx < steps.length - 1 ? (
              <ChevronRight className="h-3 w-3 shrink-0 text-zinc-700" />
            ) : null}
          </React.Fragment>
        );
      })}
    </div>
  );
}
