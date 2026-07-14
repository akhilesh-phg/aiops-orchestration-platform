"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { Badge, Button, Card, CardContent, CardHeader, CardTitle } from "@aiops/ui";
import type { LLMInteractionSummary } from "@aiops/shared-types";

import { fetchLlmInteractions, fetchLlmSummary } from "@/lib/api";
import { canViewPromptInspector } from "@/lib/rbac";
import { useSession } from "@/lib/session";

interface LlmRow {
  id: string;
  timestamp: string;
  agent_id: string | null;
  model: string;
  provider: string;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  cost_usd: number;
  latency_ms: number;
  status: string;
}

export function LlmDashboard() {
  const { user } = useSession();
  const canViewPrompts = canViewPromptInspector(user?.role ?? "viewer");

  const [summary, setSummary] = useState<LLMInteractionSummary | null>(null);
  const [interactions, setInteractions] = useState<LlmRow[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([fetchLlmSummary(), fetchLlmInteractions(30)])
      .then(([s, rows]) => {
        setSummary(s);
        setInteractions(rows);
      })
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        {canViewPrompts ? (
          <Button size="sm" variant="outline" asChild>
            <Link href="/llm/prompts">Prompt inspector</Link>
          </Button>
        ) : (
          <Button size="sm" variant="outline" disabled title="Requires admin role">
            Prompt inspector
          </Button>
        )}
      </div>

      {error ? <p className="text-sm text-muted-foreground">{error}</p> : null}

      {summary ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard label="Total cost" value={`$${summary.totalCostUsd.toFixed(2)}`} />
          <StatCard label="API calls" value={summary.totalCalls.toLocaleString()} />
          <StatCard label="Tokens" value={summary.totalTokens.toLocaleString()} />
          <StatCard label="Avg latency" value={`${summary.avgLatencyMs.toFixed(0)}ms`} />
        </div>
      ) : null}

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Recent interactions</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-border text-muted-foreground">
                <tr>
                  <th className="pb-2 pr-4">Time</th>
                  <th className="pb-2 pr-4">Model</th>
                  <th className="pb-2 pr-4">Tokens</th>
                  <th className="pb-2 pr-4">Cost</th>
                  <th className="pb-2">Status</th>
                </tr>
              </thead>
              <tbody>
                {interactions.map((row) => (
                  <tr key={row.id} className="border-b border-border/50">
                    <td className="py-2 pr-4 text-xs whitespace-nowrap">
                      {new Date(row.timestamp).toLocaleString()}
                    </td>
                    <td className="py-2 pr-4">
                      <span className="font-mono text-xs">{row.model}</span>
                      <span className="ml-1 text-xs text-muted-foreground">({row.provider})</span>
                    </td>
                    <td className="py-2 pr-4">{row.total_tokens}</td>
                    <td className="py-2 pr-4">${row.cost_usd.toFixed(4)}</td>
                    <td className="py-2">
                      <Badge variant={row.status === "success" ? "success" : "danger"}>
                        {row.status}
                      </Badge>
                    </td>
                  </tr>
                ))}
                {interactions.length === 0 && !error ? (
                  <tr>
                    <td colSpan={5} className="py-6 text-center text-muted-foreground">
                      No LLM interactions recorded
                    </td>
                  </tr>
                ) : null}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: string }) {
  return (
    <Card>
      <CardContent className="pt-4">
        <p className="text-xs text-muted-foreground">{label}</p>
        <p className="mt-1 text-2xl font-bold">{value}</p>
      </CardContent>
    </Card>
  );
}
