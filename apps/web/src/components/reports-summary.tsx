"use client";

import { useEffect, useState } from "react";

import type { ActivityReport } from "@aiops/shared-types";

import { fetchAgentActivityReport } from "@/lib/api";

export function ReportsSummary() {
  const [report, setReport] = useState<ActivityReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [periodDays, setPeriodDays] = useState(7);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      setLoading(true);
      setError(null);
      try {
        const data = await fetchAgentActivityReport(periodDays);
        if (!cancelled) setReport(data);
      } catch (e) {
        if (!cancelled) setError(e instanceof Error ? e.message : "Failed to load report");
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [periodDays]);

  if (loading) {
    return <p className="text-sm text-muted-foreground">Loading report…</p>;
  }

  if (error) {
    return <p className="text-sm text-destructive">{error}</p>;
  }

  if (!report) return null;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-4">
        <label className="text-sm text-muted-foreground">
          Period
          <select
            className="ml-2 rounded-md border border-border bg-background px-2 py-1 text-sm"
            value={periodDays}
            onChange={(e) => setPeriodDays(Number(e.target.value))}
          >
            <option value={7}>Last 7 days</option>
            <option value={14}>Last 14 days</option>
            <option value={30}>Last 30 days</option>
          </select>
        </label>
        <span className="text-xs text-muted-foreground">
          Generated {new Date(report.generatedAt).toLocaleString()}
        </span>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <StatCard label="Total tasks" value={report.totalTasks} />
        <StatCard label="Active agents" value={report.totalAgents} />
        <StatCard
          label="Activity events"
          value={Object.values(report.eventCountsByType).reduce((a, b) => a + b, 0)}
        />
      </div>

      <section className="rounded-lg border border-border overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-muted/50 text-left">
            <tr>
              <th className="px-4 py-2 font-medium">Agent</th>
              <th className="px-4 py-2 font-medium">Type</th>
              <th className="px-4 py-2 font-medium">Mode</th>
              <th className="px-4 py-2 font-medium text-right">Tasks</th>
              <th className="px-4 py-2 font-medium text-right">Completed</th>
              <th className="px-4 py-2 font-medium text-right">Pending</th>
              <th className="px-4 py-2 font-medium text-right">Avg confidence</th>
            </tr>
          </thead>
          <tbody>
            {report.agents.map((agent) => (
              <tr key={agent.agentId} className="border-t border-border">
                <td className="px-4 py-2 font-medium">{agent.agentName}</td>
                <td className="px-4 py-2 text-muted-foreground">{agent.agentType}</td>
                <td className="px-4 py-2 capitalize">{agent.mode}</td>
                <td className="px-4 py-2 text-right">{agent.totalTasks}</td>
                <td className="px-4 py-2 text-right">{agent.completedTasks}</td>
                <td className="px-4 py-2 text-right">{agent.pendingApprovalTasks}</td>
                <td className="px-4 py-2 text-right">
                  {agent.avgConfidence != null ? `${(agent.avgConfidence * 100).toFixed(0)}%` : "—"}
                </td>
              </tr>
            ))}
            {report.agents.length === 0 && (
              <tr>
                <td colSpan={7} className="px-4 py-6 text-center text-muted-foreground">
                  No agent activity in this period
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </section>

      {Object.keys(report.eventCountsByType).length > 0 && (
        <section className="rounded-lg border border-border p-4">
          <h3 className="mb-3 text-sm font-semibold">Activity by event type</h3>
          <ul className="space-y-1 text-sm">
            {Object.entries(report.eventCountsByType).map(([type, count]) => (
              <li key={type} className="flex justify-between">
                <span className="font-mono text-xs">{type}</span>
                <span>{count}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-lg border border-border p-4">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className="mt-1 text-2xl font-bold">{value}</p>
    </div>
  );
}
