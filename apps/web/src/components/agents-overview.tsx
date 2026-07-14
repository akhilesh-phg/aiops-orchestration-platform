"use client";

import { useEffect, useState } from "react";

import type { Agent } from "@aiops/shared-types";

import { fetchAgents } from "@/lib/api";

function StatusBadge({ status }: { status: string }) {
  const colors: Record<string, string> = {
    idle: "bg-muted text-muted-foreground",
    running: "bg-primary/20 text-primary",
    stopped: "bg-red-500/15 text-red-400",
  };
  return (
    <span
      className={`rounded-full px-2 py-0.5 text-xs font-medium capitalize ${colors[status] ?? colors.idle}`}
    >
      {status}
    </span>
  );
}

export function AgentsOverview() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchAgents()
      .then(setAgents)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, []);

  return (
    <div className="rounded-xl border border-border bg-card p-5">
      <h3 className="mb-4 text-sm font-medium text-muted-foreground">Agents</h3>
      {error && <p className="text-sm text-muted-foreground">{error}</p>}
      {!error && agents.length === 0 && (
        <p className="text-sm text-muted-foreground">No agents configured</p>
      )}
      <ul className="space-y-3">
        {agents.map((agent) => (
          <li
            key={agent.id}
            className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border/60 bg-background/50 px-3 py-2"
          >
            <div>
              <p className="font-medium">{agent.name}</p>
              <p className="text-xs text-muted-foreground">
                {agent.agentType} · {agent.environment} · {agent.mode}
              </p>
            </div>
            <StatusBadge status={agent.status} />
          </li>
        ))}
      </ul>
    </div>
  );
}

export function AgentsList() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchAgents()
      .then(setAgents)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, []);

  if (error) return <p className="text-sm text-muted-foreground">{error}</p>;

  return (
    <div className="grid gap-4 sm:grid-cols-2">
      {agents.map((agent) => (
        <div key={agent.id} className="rounded-xl border border-border bg-card p-5">
          <div className="mb-3 flex items-start justify-between">
            <div>
              <h3 className="font-semibold">{agent.name}</h3>
              <p className="text-sm text-muted-foreground">{agent.agentType}</p>
            </div>
            <StatusBadge status={agent.status} />
          </div>
          <dl className="grid grid-cols-2 gap-2 text-sm">
            <div>
              <dt className="text-muted-foreground">Mode</dt>
              <dd className="capitalize">{agent.mode}</dd>
            </div>
            <div>
              <dt className="text-muted-foreground">Environment</dt>
              <dd className="capitalize">{agent.environment}</dd>
            </div>
          </dl>
          {agent.config?.description ? (
            <p className="mt-3 text-xs text-muted-foreground">
              {String(agent.config.description)}
            </p>
          ) : null}
        </div>
      ))}
    </div>
  );
}
