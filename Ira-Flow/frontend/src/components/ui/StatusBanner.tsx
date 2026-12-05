import React from "react";
import { AlertTriangle, Info } from "lucide-react";

export function StatusBanner({
  tone = "warning",
  title,
  message,
  action,
}: {
  tone?: "warning" | "error" | "info";
  title: string;
  message: string;
  action?: React.ReactNode;
}) {
  const styles = {
    warning: "border-[#D4A359]/30 bg-[#D4A359]/10 text-[#F3D8A8]",
    error: "border-red-500/30 bg-red-950/40 text-red-200",
    info: "border-white/10 bg-zinc-900/80 text-zinc-200",
  };

  return (
    <div
      className={`flex flex-col gap-3 rounded-xl border px-4 py-3.5 sm:flex-row sm:items-center sm:justify-between ${styles[tone]}`}
    >
      <div className="flex items-start gap-3">
        {tone === "info" ? (
          <Info className="mt-0.5 h-4 w-4 shrink-0 opacity-80" />
        ) : (
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 opacity-90" />
        )}
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider">{title}</p>
          <p className="mt-0.5 text-xs leading-relaxed opacity-90">{message}</p>
        </div>
      </div>
      {action ? <div className="shrink-0">{action}</div> : null}
    </div>
  );
}
