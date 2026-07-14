"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { ArrowLeft, Bot, FileWarning, GraduationCap, Shield } from "lucide-react";

import { ActionTooltip, Badge, Button, Card } from "@aiops/ui";

import { ResponsiveTable } from "@/components/layout/responsive-table";
import { fetchEUAIActDashboard, type EUAIActDashboard } from "@/lib/api";

export default function EUAIActCompliancePage() {
  const [data, setData] = useState<EUAIActDashboard | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      setData(await fetchEUAIActDashboard());
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load EU AI Act dashboard");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  if (loading) {
    return <p className="text-sm text-muted-foreground">Loading EU AI Act compliance…</p>;
  }

  if (error) {
    return (
      <p className="rounded-md border border-destructive/50 bg-destructive/10 p-3 text-sm">
        {error}
      </p>
    );
  }

  if (!data) return null;

  return (
    <div className="space-y-6">
      <ActionTooltip label="Back to compliance overview">
        <Button variant="ghost" size="sm" className="min-h-11" asChild>
          <Link href="/compliance">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Compliance
          </Link>
        </Button>
      </ActionTooltip>

      <div>
        <h2 className="text-2xl font-bold">EU AI Act</h2>
        <p className="mt-1 text-muted-foreground">
          Risk classification, FRIA, literacy, kill switch, and oversight
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Widget
          icon={<Bot className="h-5 w-5 text-violet-400" />}
          label="Risk classifications"
          value={String(data.riskClassifications.length)}
        />
        <Widget
          icon={<FileWarning className="h-5 w-5 text-amber-400" />}
          label="Open FRIAs"
          value={String(data.friaOpenCount)}
        />
        <Widget
          icon={<GraduationCap className="h-5 w-5 text-emerald-400" />}
          label="AI literacy completion"
          value={`${data.literacyCompletionPct}%`}
        />
        <Widget
          icon={<Shield className="h-5 w-5 text-rose-400" />}
          label="Kill switch"
          value={data.killSwitchActive ? "ACTIVE" : "Off"}
          highlight={data.killSwitchActive}
        />
      </div>

      <section className="rounded-lg border border-border p-4">
        <div className="flex items-center justify-between">
          <h3 className="font-semibold">Risk classification matrix</h3>
          <Button size="sm" variant="outline" asChild>
            <Link href="/safety">Safety controls</Link>
          </Button>
        </div>
        <ResponsiveTable
          columns={[
            {
              key: "agent",
              header: "Agent",
              primary: true,
              render: (r) => r.agentId,
            },
            { key: "env", header: "Environment", render: (r) => r.environment },
            {
              key: "risk",
              header: "Risk level",
              render: (r) => (
                <Badge
                  variant={
                    r.riskLevel === "high" || r.riskLevel === "prohibited"
                      ? "destructive"
                      : "secondary"
                  }
                >
                  {r.riskLevel}
                </Badge>
              ),
            },
            {
              key: "annex",
              header: "Annex III",
              render: (r) => r.annexIiiCategory ?? "—",
            },
          ]}
          rows={data.riskClassifications}
          rowKey={(r) => r.id}
          emptyMessage="No classifications yet — agents receive defaults on creation"
        />
      </section>

      <section className="grid gap-4 lg:grid-cols-2">
        <Card className="p-4">
          <h3 className="font-semibold">FRIA status</h3>
          <p className="mt-2 text-sm text-muted-foreground">
            Completed: {data.friaCompletedCount} · Open: {data.friaOpenCount}
          </p>
          <Button size="sm" className="mt-3" variant="outline" asChild>
            <Link href="/onboarding/ai-literacy">AI literacy module</Link>
          </Button>
        </Card>
        <Card className="p-4">
          <h3 className="font-semibold">Recent oversight (30 days)</h3>
          <ul className="mt-2 max-h-40 space-y-1 overflow-y-auto text-sm">
            {data.recentOversightInterventions.length === 0 ? (
              <li className="text-muted-foreground">No interventions recorded</li>
            ) : (
              data.recentOversightInterventions.map((e) => (
                <li key={e.id}>
                  <span className="text-muted-foreground">{e.timestamp.slice(0, 10)}</span>{" "}
                  {e.action}
                </li>
              ))
            )}
          </ul>
          <p className="mt-2 text-xs text-muted-foreground">
            Transparency disclosures: {data.recentTransparencyDisclosures}
          </p>
        </Card>
      </section>
    </div>
  );
}

function Widget({
  icon,
  label,
  value,
  highlight,
}: {
  icon: React.ReactNode;
  label: string;
  value: string;
  highlight?: boolean;
}) {
  return (
    <Card className={`p-4 ${highlight ? "border-rose-500/50 bg-rose-500/5" : ""}`}>
      <div className="flex items-center gap-2">{icon}</div>
      <p className="mt-2 text-xs text-muted-foreground">{label}</p>
      <p className="text-xl font-bold">{value}</p>
    </Card>
  );
}
