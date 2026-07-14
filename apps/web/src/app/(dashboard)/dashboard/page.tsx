import Link from "next/link";

import { AgentHealthGrid } from "@/components/dashboard/agent-health-grid";
import { MetricCards } from "@/components/dashboard/metric-cards";
import { PendingApprovalsSummary } from "@/components/dashboard/pending-approvals-summary";
import { ActivityPreview } from "@/components/activity-preview";
import { LlmCostWidget } from "@/components/llm-cost-widget";

export default function DashboardPage() {
  return (
    <div className="space-y-8">
      <section>
        <h2 className="text-2xl font-bold tracking-tight sm:text-3xl">Dashboard</h2>
        <p className="mt-1 text-sm text-muted-foreground sm:text-base">
          Platform overview — agents, approvals, incidents, and LLM costs
        </p>
      </section>

      <MetricCards />

      <section className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <AgentHealthGrid />
        </div>
        <div className="space-y-6">
          <LlmCostWidget showDetailsLink />
          <PendingApprovalsSummary />
        </div>
      </section>

      <section>
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-lg font-semibold">Recent Activity</h3>
          <Link href="/activity" className="text-sm text-primary hover:underline">
            View all
          </Link>
        </div>
        <ActivityPreview limit={8} />
      </section>
    </div>
  );
}
