"use client";

import { useCallback, useEffect, useState } from "react";

import { Button } from "@aiops/ui";
import type { KnowledgeGraph } from "@aiops/shared-types";

import { fetchKnowledgeGraph, seedKnowledgeGraph } from "@/lib/api";

const NODE_COLORS: Record<string, string> = {
  Service: "bg-blue-500/20 text-blue-700 dark:text-blue-300 border-blue-500/40",
  Incident: "bg-red-500/20 text-red-700 dark:text-red-300 border-red-500/40",
  Runbook: "bg-emerald-500/20 text-emerald-700 dark:text-emerald-300 border-emerald-500/40",
  Deployment: "bg-amber-500/20 text-amber-700 dark:text-amber-300 border-amber-500/40",
  Agent: "bg-violet-500/20 text-violet-700 dark:text-violet-300 border-violet-500/40",
  AgentAction: "bg-slate-500/20 text-slate-700 dark:text-slate-300 border-slate-500/40",
};

export function KnowledgeGraphView() {
  const [graph, setGraph] = useState<KnowledgeGraph | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [seeding, setSeeding] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchKnowledgeGraph();
      setGraph(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load graph");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function handleSeed() {
    setSeeding(true);
    try {
      const data = await seedKnowledgeGraph();
      setGraph(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Seed failed");
    } finally {
      setSeeding(false);
    }
  }

  if (loading) {
    return <p className="text-sm text-muted-foreground">Loading knowledge graph…</p>;
  }

  if (error) {
    return (
      <div className="rounded-lg border border-destructive/50 bg-destructive/10 p-4 text-sm text-destructive">
        {error}
        <Button variant="outline" size="sm" className="mt-3" onClick={load}>
          Retry
        </Button>
      </div>
    );
  }

  if (!graph) return null;

  const incidents = graph.nodes.filter((n) => n.type === "Incident");

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-3">
        <div className="flex flex-wrap gap-2 text-xs">
          <span className="rounded-full bg-muted px-2 py-1">
            {graph.stats.services ?? 0} services
          </span>
          <span className="rounded-full bg-muted px-2 py-1">
            {graph.stats.incidents ?? incidents.length} incidents
          </span>
          <span className="rounded-full bg-muted px-2 py-1">
            {graph.stats.edges ?? graph.edges.length} edges
          </span>
        </div>
        <Button variant="outline" size="sm" onClick={handleSeed} disabled={seeding}>
          {seeding ? "Seeding…" : "Seed demo data"}
        </Button>
      </div>

      <section className="grid gap-4 lg:grid-cols-2">
        <div className="rounded-lg border border-border p-4">
          <h3 className="mb-3 text-sm font-semibold">Service dependencies</h3>
          <ul className="space-y-2 text-sm">
            {graph.edges
              .filter((e) => e.type === "DEPENDS_ON")
              .map((e) => (
                <li key={e.id} className="font-mono text-xs sm:text-sm">
                  <span className="text-foreground">{e.source}</span>
                  <span className="mx-2 text-muted-foreground">→</span>
                  <span className="text-foreground">{e.target}</span>
                </li>
              ))}
            {graph.edges.filter((e) => e.type === "DEPENDS_ON").length === 0 && (
              <li className="text-muted-foreground">No dependencies yet</li>
            )}
          </ul>
        </div>

        <div className="rounded-lg border border-border p-4">
          <h3 className="mb-3 text-sm font-semibold">Incident patterns</h3>
          <ul className="space-y-2">
            {incidents.map((inc) => (
              <li
                key={inc.id}
                className="rounded-md border border-border px-3 py-2 text-sm"
              >
                <span className="font-medium">{inc.label}</span>
                {inc.properties.severity != null && (
                  <span className="ml-2 text-xs text-muted-foreground">
                    ({String(inc.properties.severity)})
                  </span>
                )}
              </li>
            ))}
            {incidents.length === 0 && (
              <li className="text-sm text-muted-foreground">No incidents recorded</li>
            )}
          </ul>
        </div>
      </section>

      <section className="rounded-lg border border-border p-4">
        <h3 className="mb-3 text-sm font-semibold">All nodes</h3>
        <div className="flex flex-wrap gap-2">
          {graph.nodes.map((node) => (
            <span
              key={node.id}
              className={`rounded-md border px-2 py-1 text-xs ${NODE_COLORS[node.type] ?? "bg-muted"}`}
              title={node.type}
            >
              {node.label}
            </span>
          ))}
        </div>
      </section>
    </div>
  );
}
