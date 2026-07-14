"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Bot, CheckCircle, AlertTriangle, Rocket } from "lucide-react";

import { Card, CardContent } from "@aiops/ui";

import { fetchAgents, fetchApprovals, fetchActivity } from "@/lib/api";

export function MetricCards() {
  const [metrics, setMetrics] = useState({
    agentsRunning: 0,
    totalAgents: 0,
    pendingApprovals: 0,
    activeIncidents: 0,
    deploymentsToday: 0,
  });

  useEffect(() => {
    Promise.all([fetchAgents(), fetchApprovals(), fetchActivity(100)])
      .then(([agents, approvals, activity]) => {
        const today = new Date().toDateString();
        setMetrics({
          agentsRunning: agents.filter((a) => a.status === "running").length,
          totalAgents: agents.length,
          pendingApprovals: approvals.filter((a) => a.status === "pending").length,
          activeIncidents: activity.filter(
            (e) => e.eventType.includes("incident") && e.severity !== "info",
          ).length,
          deploymentsToday: activity.filter(
            (e) =>
              e.eventType.includes("deploy") &&
              new Date(e.timestamp).toDateString() === today,
          ).length,
        });
      })
      .catch(() => {});
  }, []);

  const cards = [
    {
      label: "Agents Running",
      value: `${metrics.agentsRunning}/${metrics.totalAgents}`,
      href: "/agents",
      icon: Bot,
      tooltip: `${metrics.agentsRunning} of ${metrics.totalAgents} agents active`,
    },
    {
      label: "Pending Approvals",
      value: metrics.pendingApprovals,
      href: "/approvals",
      icon: CheckCircle,
      tooltip: `${metrics.pendingApprovals} actions awaiting approval`,
    },
    {
      label: "Active Incidents",
      value: metrics.activeIncidents,
      href: "/activity?filter=incidents",
      icon: AlertTriangle,
      tooltip: `${metrics.activeIncidents} unresolved incidents`,
    },
    {
      label: "Deployments Today",
      value: metrics.deploymentsToday,
      href: "/activity?filter=deployments",
      icon: Rocket,
      tooltip: `${metrics.deploymentsToday} deployments today`,
    },
  ];

  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {cards.map((card) => (
        <Link key={card.href} href={card.href} title={card.tooltip}>
          <Card className="transition-colors hover:border-primary/40">
            <CardContent className="flex items-center gap-4 p-5">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/15">
                <card.icon className="h-5 w-5 text-primary" />
              </div>
              <div>
                <p className="text-xs text-muted-foreground">{card.label}</p>
                <p className="text-2xl font-bold">{card.value}</p>
              </div>
            </CardContent>
          </Card>
        </Link>
      ))}
    </div>
  );
}
