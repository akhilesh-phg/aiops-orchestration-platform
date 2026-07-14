"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import {
  Button,
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  Input,
} from "@aiops/ui";
import type { ActivityReport } from "@aiops/shared-types";

import { fetchAgentActivityReport } from "@/lib/api";
import { canScheduleReports } from "@/lib/rbac";
import { useSession } from "@/lib/session";

const REPORT_TYPES = [
  {
    id: "agent-activity",
    title: "Agent Activity",
    description: "Task volume, completion rates, and confidence by agent",
  },
  {
    id: "confidence",
    title: "Confidence Analysis",
    description: "Confidence score distribution and approval patterns",
  },
  {
    id: "compliance",
    title: "Compliance Summary",
    description: "Audit coverage and policy adherence metrics",
  },
] as const;

export function ReportsPanel() {
  const { user } = useSession();
  const canSchedule = canScheduleReports(user?.role ?? "viewer");

  const [report, setReport] = useState<ActivityReport | null>(null);
  const [periodDays, setPeriodDays] = useState(7);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [generateOpen, setGenerateOpen] = useState(false);
  const [selectedType, setSelectedType] = useState<string>(REPORT_TYPES[0].id);
  const [pastReports, setPastReports] = useState<
    Array<{ id: string; type: string; generatedAt: string }>
  >([]);

  const loadReport = async (days: number) => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchAgentActivityReport(days);
      setReport(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load report");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadReport(periodDays);
  }, [periodDays]);

  const handleGenerate = async () => {
    setGenerateOpen(false);
    setLoading(true);
    try {
      const data = await fetchAgentActivityReport(periodDays);
      setReport(data);
      setPastReports((prev) => [
        {
          id: crypto.randomUUID(),
          type: selectedType,
          generatedAt: new Date().toISOString(),
        },
        ...prev,
      ].slice(0, 10));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to generate");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-3">
        {REPORT_TYPES.map((rt) => (
          <Card
            key={rt.id}
            className={`cursor-pointer transition-colors hover:border-primary/40 ${
              selectedType === rt.id ? "border-primary" : ""
            }`}
            onClick={() => setSelectedType(rt.id)}
          >
            <CardHeader>
              <CardTitle className="text-base">{rt.title}</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">{rt.description}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="flex flex-wrap items-center gap-3">
        <Button onClick={() => setGenerateOpen(true)}>Generate report</Button>
        {canSchedule ? (
          <Button variant="outline" asChild>
            <Link href="/reports/schedules">Manage schedules</Link>
          </Button>
        ) : (
          <Button variant="outline" disabled title="Requires admin role">
            Manage schedules
          </Button>
        )}
        <label className="text-sm text-muted-foreground">
          Period
          <select
            className="ml-2 rounded-md border border-border bg-background px-2 py-1 text-sm"
            value={periodDays}
            onChange={(e) => setPeriodDays(Number(e.target.value))}
          >
            <option value={7}>7 days</option>
            <option value={14}>14 days</option>
            <option value={30}>30 days</option>
          </select>
        </label>
      </div>

      {loading ? <p className="text-sm text-muted-foreground">Loading report…</p> : null}
      {error ? <p className="text-sm text-destructive">{error}</p> : null}

      {report ? (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Agent activity summary</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="mb-4 text-xs text-muted-foreground">
              Generated {new Date(report.generatedAt).toLocaleString()}
            </p>
            <div className="grid gap-4 sm:grid-cols-3 mb-4">
              <Stat label="Total tasks" value={report.totalTasks} />
              <Stat label="Agents" value={report.totalAgents} />
              <Stat
                label="Events"
                value={Object.values(report.eventCountsByType).reduce((a, b) => a + b, 0)}
              />
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-muted/50 text-left">
                  <tr>
                    <th className="px-3 py-2">Agent</th>
                    <th className="px-3 py-2 text-right">Tasks</th>
                    <th className="px-3 py-2 text-right">Completed</th>
                  </tr>
                </thead>
                <tbody>
                  {report.agents.map((a) => (
                    <tr key={a.agentId} className="border-t border-border">
                      <td className="px-3 py-2">{a.agentName}</td>
                      <td className="px-3 py-2 text-right">{a.totalTasks}</td>
                      <td className="px-3 py-2 text-right">{a.completedTasks}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      ) : null}

      {pastReports.length > 0 ? (
        <section>
          <h3 className="mb-3 text-sm font-semibold">Past reports (this session)</h3>
          <ul className="space-y-2 text-sm">
            {pastReports.map((r) => (
              <li key={r.id} className="rounded-lg border border-border px-3 py-2">
                <span className="font-medium capitalize">{r.type.replace("-", " ")}</span>
                <span className="ml-2 text-muted-foreground">
                  {new Date(r.generatedAt).toLocaleString()}
                </span>
              </li>
            ))}
          </ul>
        </section>
      ) : null}

      <Dialog open={generateOpen} onOpenChange={setGenerateOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Generate report</DialogTitle>
            <DialogDescription>
              Generate a {selectedType.replace("-", " ")} report for the last {periodDays} days.
            </DialogDescription>
          </DialogHeader>
          <Input type="number" value={periodDays} readOnly className="hidden" />
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setGenerateOpen(false)}>
              Cancel
            </Button>
            <Button onClick={handleGenerate}>Generate</Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-lg border border-border p-3">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className="text-xl font-bold">{value}</p>
    </div>
  );
}
