"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";

import { Badge, Button, Input } from "@aiops/ui";
import type { Agent, AgentMode, AgentStatus } from "@aiops/shared-types";

import { fetchAgents, startAgent, stopAgent } from "@/lib/api";
import { canConfigureAgents } from "@/lib/rbac";
import { useSession } from "@/lib/session";

const MODE_LABELS: Record<AgentMode, string> = {
  advisory: "Advisory",
  supervised: "Supervised",
  autonomous: "Autonomous",
};

function StatusBadge({ status }: { status: AgentStatus }) {
  const variant =
    status === "running" ? "success" : status === "stopped" ? "danger" : "secondary";
  return (
    <Badge variant={variant} className="capitalize">
      {status}
    </Badge>
  );
}

export default function AgentsPage() {
  const { user } = useSession();
  const canConfigure = canConfigureAgents(user?.role ?? "viewer");

  const [agents, setAgents] = useState<Agent[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loadingId, setLoadingId] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [modeFilter, setModeFilter] = useState<AgentMode | "all">("all");
  const [statusFilter, setStatusFilter] = useState<AgentStatus | "all">("all");

  const load = useCallback(() => {
    fetchAgents()
      .then(setAgents)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const filtered = useMemo(() => {
    return agents.filter((a) => {
      if (modeFilter !== "all" && a.mode !== modeFilter) return false;
      if (statusFilter !== "all" && a.status !== statusFilter) return false;
      if (search) {
        const q = search.toLowerCase();
        return (
          a.name.toLowerCase().includes(q) ||
          a.agentType.toLowerCase().includes(q) ||
          a.environment.toLowerCase().includes(q)
        );
      }
      return true;
    });
  }, [agents, modeFilter, statusFilter, search]);

  const handleStart = async (id: string) => {
    setLoadingId(id);
    try {
      const updated = await startAgent(id);
      setAgents((prev) => prev.map((a) => (a.id === id ? updated : a)));
    } catch {
      setAgents((prev) =>
        prev.map((a) => (a.id === id ? { ...a, status: "running" as const } : a)),
      );
    } finally {
      setLoadingId(null);
    }
  };

  const handleStop = async (id: string) => {
    setLoadingId(id);
    try {
      const updated = await stopAgent(id);
      setAgents((prev) => prev.map((a) => (a.id === id ? updated : a)));
    } catch {
      setAgents((prev) =>
        prev.map((a) => (a.id === id ? { ...a, status: "stopped" as const } : a)),
      );
    } finally {
      setLoadingId(null);
    }
  };

  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Agents</h2>
        <p className="mt-1 text-muted-foreground">
          CI/CD and Monitoring agents running in Advisory mode
        </p>
      </section>

      <div className="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-center">
        <Input
          placeholder="Search agents…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="max-w-xs"
        />
        <select
          className="rounded-md border border-border bg-background px-3 py-2 text-sm"
          value={modeFilter}
          onChange={(e) => setModeFilter(e.target.value as AgentMode | "all")}
        >
          <option value="all">All modes</option>
          <option value="advisory">Advisory</option>
          <option value="supervised">Supervised</option>
          <option value="autonomous">Autonomous</option>
        </select>
        <select
          className="rounded-md border border-border bg-background px-3 py-2 text-sm"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value as AgentStatus | "all")}
        >
          <option value="all">All statuses</option>
          <option value="idle">Idle</option>
          <option value="running">Running</option>
          <option value="stopped">Stopped</option>
        </select>
      </div>

      {error ? <p className="text-sm text-muted-foreground">{error}</p> : null}

      <div className="grid gap-4 sm:grid-cols-2">
        {filtered.map((agent) => (
          <div key={agent.id} className="rounded-xl border border-border bg-card p-5">
            <div className="mb-3 flex items-start justify-between gap-2">
              <div>
                <Link href={`/agents/${agent.id}`} className="font-semibold hover:text-primary">
                  {agent.name}
                </Link>
                <p className="text-sm text-muted-foreground">{agent.agentType}</p>
              </div>
              <StatusBadge status={agent.status} />
            </div>
            <dl className="grid grid-cols-2 gap-2 text-sm">
              <div>
                <dt className="text-muted-foreground">Mode</dt>
                <dd>{MODE_LABELS[agent.mode] ?? agent.mode}</dd>
              </div>
              <div>
                <dt className="text-muted-foreground">Environment</dt>
                <dd className="capitalize">{agent.environment}</dd>
              </div>
            </dl>
            <div className="mt-4 flex flex-wrap gap-2">
              <Button size="sm" variant="outline" asChild>
                <Link href={`/agents/${agent.id}`}>View</Link>
              </Button>
              {canConfigure ? (
                <Button size="sm" variant="outline" asChild>
                  <Link href={`/agents/${agent.id}`}>Configure</Link>
                </Button>
              ) : (
                <Button size="sm" variant="outline" disabled title="Requires admin role">
                  Configure
                </Button>
              )}
              {agent.status !== "running" ? (
                <Button
                  size="sm"
                  disabled={loadingId === agent.id}
                  onClick={() => handleStart(agent.id)}
                >
                  Start
                </Button>
              ) : (
                <Button
                  size="sm"
                  variant="outline"
                  disabled={loadingId === agent.id}
                  onClick={() => handleStop(agent.id)}
                >
                  Stop
                </Button>
              )}
            </div>
          </div>
        ))}
        {filtered.length === 0 && !error ? (
          <p className="col-span-2 text-sm text-muted-foreground">No agents match filters</p>
        ) : null}
      </div>
    </div>
  );
}
