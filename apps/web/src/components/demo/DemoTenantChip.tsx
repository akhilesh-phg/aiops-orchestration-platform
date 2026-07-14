"use client";

import { useState } from "react";

import { Button } from "@aiops/ui";

import { resetDemo, fetchDemoTenant } from "@/lib/api";
import { useDemo } from "@/lib/demo";
import { useSession } from "@/lib/session";

export function DemoTenantChip() {
  const { info, refresh } = useDemo();
  const { user } = useSession();
  const [tenantId, setTenantId] = useState<string | null>(info?.tenant_id ?? null);
  const [resetting, setResetting] = useState(false);

  if (!info?.demo) return null;

  const isSuperAdmin = user?.role === "super_admin";

  const loadTenant = async () => {
    try {
      const { tenant_id } = await fetchDemoTenant();
      setTenantId(tenant_id);
    } catch {
      setTenantId(info?.tenant_id ?? null);
    }
  };

  const handleReset = async () => {
    if (!confirm("Reset entire demo environment? This cannot be undone.")) return;
    setResetting(true);
    try {
      await resetDemo();
      await refresh();
      await loadTenant();
    } finally {
      setResetting(false);
    }
  };

  return (
    <div className="hidden items-center gap-2 rounded-md border border-amber-500/30 bg-amber-500/10 px-2 py-1 text-xs sm:flex">
      <span className="text-amber-200/80">Tenant</span>
      <code className="max-w-[8rem] truncate text-amber-100">{tenantId ?? "—"}</code>
      {isSuperAdmin && (
        <Button
          variant="ghost"
          size="sm"
          className="h-6 px-2 text-xs text-amber-200 hover:text-amber-50"
          onClick={handleReset}
          disabled={resetting}
        >
          {resetting ? "Resetting…" : "Reset demo"}
        </Button>
      )}
    </div>
  );
}
