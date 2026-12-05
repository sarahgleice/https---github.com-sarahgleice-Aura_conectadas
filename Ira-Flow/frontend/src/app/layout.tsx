import type { Metadata } from "next";
import "./globals.css";
import { StudioShell } from "@/components/layout/StudioShell";

export const metadata: Metadata = {
  title: "IRA FLOW | AI Cinematic Production Studio",
  description:
    "Estúdio local de produção audiovisual inteligente com agentes de IA, continuidade visual e direção cinematográfica.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="pt-BR" className="dark">
      <body className="font-sans antialiased selection:bg-[#D4A359]/30 selection:text-zinc-100">
        <StudioShell>{children}</StudioShell>
      </body>
    </html>
  );
}
