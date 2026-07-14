"use client";

import { useCallback, useEffect, useState } from "react";
import { AlertOctagon, ShieldAlert } from "lucide-react";

import { Badge, Button, Card } from "@aiops/ui";

import {
  activateKillSwitch,
  fetchEUAIActDashboard,
  releaseKillSwitch,
} from "@/lib/api";
import { PermissionButton } from "@/components/rbac/permission-button";
import { useSession } from "@/lib/session";

export default function SafetyPage() {
  const { user } = useSession();
  const role = user?.role ?? "viewer";
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [active, setActive] = useState<Array<{ id: string; scope: string; reason: string }>>(
    [],
  );
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const dash = await fetchEUAIActDashboard();
      setActive(dash.activeKillSwitches);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load safety status");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const trigger = async (scope: string, target?: string) => {
    setBusy(true);
    try {
      await activateKillSwitch(
        scope,
        `Emergency stop triggered by ${user?.sub ?? "admin"} via dashboard`,
        target,
      );
      await load();
    } finally {
      setBusy(false);
    }
  };

  const release = async (id: string) => {
    setBusy(true);
    try {
      await releaseKillSwitch(id);
      await load();
    } finally {
      setBusy(false);
    }
  };

  if (loading) {
    return <p className="text-sm text-muted-foreground">Loading safety controls…</p>;
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold flex items-center gap-2">
          <ShieldAlert className="h-7 w-7 text-rose-400" />
          Safety & Kill Switch
        </h2>
        <p className="mt-1 text-muted-foreground">
          Article 14 human oversight — stop all or scoped agent activity immediately
        </p>
      </div>

      {error && (
        <p className="rounded-md border border-destructive/50 bg-destructive/10 p-3 text-sm">
          {error}
        </p>
      )}

      <div className="grid gap-4 md:grid-cols-3">
        <PermissionButton
          minRole="admin"
          label="Activate global kill switch — stops all agents"
          className="min-h-24 w-full flex-col gap-2 bg-rose-600 hover:bg-rose-700 text-white"
          onClick={() => trigger("global")}
          disabled={busy}
        >
          <AlertOctagon className="h-6 w-6" />
          Global stop
        </PermissionButton>
        <PermissionButton
          minRole="admin"
          label="Stop all agents in production environment"
          variant="destructive"
          className="min-h-24 w-full flex-col gap-2"
          onClick={() => trigger("environment", "prod")}
          disabled={busy}
        >
          Stop production
        </PermissionButton>
        <PermissionButton
          minRole="admin"
          label="Stop a specific agent by ID"
          variant="outline"
          className="min-h-24 w-full"
          onClick={() => {
            const id = window.prompt("Agent ID to stop:");
            if (id) trigger("agent", id);
          }}
          disabled={busy}
        >
          Stop agent…
        </PermissionButton>
      </div>

      <Card className="p-4">
        <h3 className="font-semibold">Active kill switches</h3>
        {active.length === 0 ? (
          <p className="mt-2 text-sm text-muted-foreground">No active kill switches</p>
        ) : (
          <ul className="mt-3 space-y-2">
            {active.map((s) => (
              <li
                key={s.id}
                className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-border px-3 py-2 text-sm"
              >
                <div>
                  <Badge variant="destructive">{s.scope}</Badge>
                  <span className="ml-2">{s.reason}</span>
                </div>
                <PermissionButton
                  minRole="admin"
                  label="Release this kill switch"
                  size="sm"
                  variant="outline"
                  onClick={() => release(s.id)}
                  disabled={busy}
                >
                  Release
                </PermissionButton>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  );
}
