"use client";

import React from "react";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "ghost" | "danger";
  size?: "sm" | "md";
}

export function Button({
  variant = "primary",
  size = "md",
  className = "",
  children,
  ...props
}: ButtonProps) {
  const base =
    "inline-flex items-center justify-center gap-2 rounded-lg font-medium transition-colors duration-150 disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer";
  const sizes = {
    sm: "px-3 py-1.5 text-xs",
    md: "px-4 py-2 text-sm",
  };
  const variants = {
    primary: "bg-[#D4A359] text-zinc-950 hover:bg-[#dfB26D]",
    secondary:
      "bg-zinc-900 text-zinc-100 border border-white/10 hover:bg-zinc-800 hover:border-white/15",
    ghost: "bg-transparent text-zinc-300 hover:bg-white/[0.06] hover:text-zinc-100",
    danger:
      "bg-red-950/60 text-red-200 border border-red-500/30 hover:bg-red-900/60",
  };

  return (
    <button className={`${base} ${sizes[size]} ${variants[variant]} ${className}`} {...props}>
      {children}
    </button>
  );
}
