"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { Button, Card, CardContent, CardDescription, CardHeader, CardTitle } from "@aiops/ui";

import { startDemoScenario } from "@/lib/api";
import { useDemo } from "@/lib/demo";

const SCENARIOS = [
  {
    id: "cicd_failure",
    title: "Trigger CI failure",
    description: "Simulate GitHub workflow failure and supervised remediation",
    href: "/agents",
  },
  {
    id: "prod_incident",
    title: "Page incident",
    description: "Prometheus alert, PagerDuty incident, K8s scale approval",
    href: "/approvals",
  },
  {
    id: "cost_spike",
    title: "Run cost analysis",
    description: "38% AWS spend spike with rightsizing recommendation",
    href: "/agents",
  },
  {
    id: "security_vuln",
    title: "Security vulnerability",
    description: "Trivy CVE detection and Jira ticket creation",
    href: "/approvals",
  },
  {
    id: "compliance_audit",
    title: "Compliance audit",
    description: "Evidence collection, DSR, and audit chain verify",
    href: "/compliance",
  },
] as const;

export function ScenarioLauncher() {
  const { info } = useDemo();
  const router = useRouter();
  const [loading, setLoading] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  if (!info?.demo) return null;

  const handleStart = async (id: string, href: string) => {
    setLoading(id);
    setError(null);
    try {
      await startDemoScenario(id);
      router.push(href);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to start scenario");
    } finally {
      setLoading(null);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Demo scenarios</h1>
        <p className="text-sm text-muted-foreground">
          Launch scripted narratives for live sales demos. Requires operator role or above.
        </p>
      </div>
      {error && <p className="text-sm text-red-400">{error}</p>}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {SCENARIOS.map((s) => (
          <Card key={s.id}>
            <CardHeader>
              <CardTitle className="text-base">{s.title}</CardTitle>
              <CardDescription>{s.description}</CardDescription>
            </CardHeader>
            <CardContent>
              <Button
                onClick={() => handleStart(s.id, s.href)}
                disabled={loading !== null}
                className="w-full"
              >
                {loading === s.id ? "Starting…" : "Start scenario"}
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
