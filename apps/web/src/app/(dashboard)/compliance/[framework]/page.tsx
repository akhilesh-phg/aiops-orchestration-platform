"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { ArrowLeft } from "lucide-react";

import { ActionTooltip, Button } from "@aiops/ui";

import { fetchComplianceDashboard } from "@/lib/api";

const FRAMEWORK_LABELS: Record<string, string> = {
  soc2: "SOC 2 Type II",
  iso27001: "ISO 27001",
  gdpr: "GDPR",
  hipaa: "HIPAA",
  sox: "SOX",
  eu_ai_act: "EU AI Act",
};

const CONTROLS: Record<string, string[]> = {
  soc2: ["CC6.1 Logical access", "CC7.2 System monitoring", "CC8.1 Change management"],
  iso27001: ["A.9 Access control", "A.12.4 Logging", "A.18 Compliance"],
  gdpr: ["Art. 15 Right of access", "Art. 17 Erasure", "Art. 30 Records"],
  hipaa: ["164.312(a) Access", "164.312(b) Audit", "164.312(e) Transmission"],
  sox: ["Section 404 Controls", "Separation of duties", "Change management"],
  eu_ai_act: ["Art. 5 Prohibited practices", "Art. 14 Human oversight", "Art. 50 Transparency"],
};

export default function FrameworkDetailPage() {
  const params = useParams();
  const framework = String(params.framework ?? "");
  const [score, setScore] = useState<number | null>(null);

  useEffect(() => {
    fetchComplianceDashboard()
      .then((d) => setScore(d.frameworks[framework] ?? 0))
      .catch(() => setScore(0));
  }, [framework]);

  const label = FRAMEWORK_LABELS[framework] ?? framework.toUpperCase();
  const controls = CONTROLS[framework] ?? ["Control mapping available in audit export"];

  return (
    <div className="space-y-6">
      <ActionTooltip label="Back to compliance dashboard">
        <Button variant="ghost" size="sm" className="min-h-11" asChild>
          <Link href="/compliance">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Compliance
          </Link>
        </Button>
      </ActionTooltip>

      <div>
        <h2 className="text-2xl font-bold">{label}</h2>
        <p className="mt-1 text-muted-foreground">Control mapping and evidence status</p>
        {score !== null && (
          <p className="mt-2 text-3xl font-bold text-primary">{score}%</p>
        )}
      </div>

      <section className="rounded-lg border border-border p-4">
        <h3 className="font-semibold">Mapped controls</h3>
        <ul className="mt-3 space-y-2">
          {controls.map((c) => (
            <li key={c} className="flex items-center justify-between rounded-md bg-muted px-3 py-2 text-sm">
              <span>{c}</span>
              <span className="text-primary">Evidence linked</span>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
