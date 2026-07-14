"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { Badge, Card, CardContent, CardHeader, CardTitle } from "@aiops/ui";
import type { Agent } from "@aiops/shared-types";

import { fetchAgents } from "@/lib/api";

const MODE_LABELS: Record<string, string> = {
  advisory: "Advisory",
  supervised: "Supervised",
  autonomous: "Autonomous",
};

export function AgentHealthGrid() {
  const [agents, setAgents] = useState<Agent[]>([]);

  useEffect(() => {
    fetchAgents().then(setAgents).catch(() => {});
  }, []);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Agent Health</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid gap-3 sm:grid-cols-2">
          {agents.map((agent) => {
            const healthy = agent.status === "running" || agent.status === "idle";
            return (
              <Link
                key={agent.id}
                href={`/agents/${agent.id}`}
                title={`${agent.name} — ${healthy ? "Healthy" : "Needs attention"} — ${MODE_LABELS[agent.mode] ?? agent.mode}`}
                className="flex items-center gap-3 rounded-lg border border-border p-3 transition-colors hover:border-primary/40"
              >
                <span
                  className={`h-2.5 w-2.5 shrink-0 rounded-full ${healthy ? "bg-emerald-400" : "bg-red-400"}`}
                />
                <div className="min-w-0 flex-1">
                  <p className="truncate font-medium">{agent.name}</p>
                  <p className="text-xs text-muted-foreground">{agent.agentType}</p>
                </div>
                <Badge variant={healthy ? "success" : "danger"} className="shrink-0 capitalize">
                  {agent.status}
                </Badge>
              </Link>
            );
          })}
          {agents.length === 0 && (
            <p className="col-span-2 text-sm text-muted-foreground">No agents configured</p>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
