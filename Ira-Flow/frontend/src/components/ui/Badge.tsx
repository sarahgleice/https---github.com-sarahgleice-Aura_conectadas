import React from "react";

type BadgeTone = "neutral" | "amber" | "green" | "red" | "blue";

const TONES: Record<BadgeTone, string> = {
  neutral: "bg-zinc-800/80 text-zinc-300 border-white/10",
  amber: "bg-[#D4A359]/15 text-[#E5BC7A] border-[#D4A359]/30",
  green: "bg-emerald-500/10 text-emerald-300 border-emerald-500/25",
  red: "bg-red-500/10 text-red-300 border-red-500/25",
  blue: "bg-sky-500/10 text-sky-300 border-sky-500/25",
};

export function Badge({
  children,
  tone = "neutral",
  className = "",
}: {
  children: React.ReactNode;
  tone?: BadgeTone;
  className?: string;
}) {
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-md border px-2 py-0.5 text-[11px] font-medium tracking-wide ${TONES[tone]} ${className}`}
    >
      {children}
    </span>
  );
}
