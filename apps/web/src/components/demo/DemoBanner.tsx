"use client";

import { AlertTriangle } from "lucide-react";

import { useDemo } from "@/lib/demo";

export function DemoBanner() {
  const { info, loading } = useDemo();

  if (loading || !info?.demo || info.branding?.hide_banner) return null;

  const client = info.branding?.client_name;

  return (
    <div className="sticky top-0 z-50 flex items-center justify-center gap-2 border-b border-amber-500/30 bg-amber-500/10 px-4 py-2 text-sm text-amber-200">
      <AlertTriangle className="h-4 w-4 shrink-0 text-amber-400" />
      <span>
        You are using the Purplehornbill <strong>DEMO</strong> environment
        {client ? ` for ${client}` : ""} — all data is simulated.
      </span>
    </div>
  );
}
