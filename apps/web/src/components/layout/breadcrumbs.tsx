"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { ChevronRight } from "lucide-react";

const LABELS: Record<string, string> = {
  dashboard: "Dashboard",
  agents: "Agents",
  approvals: "Approval Queue",
  activity: "Activity Feed",
  connectors: "Connectors",
  new: "Add Connector",
  settings: "Settings",
  general: "General",
  security: "Security",
  notifications: "Notifications",
  theme: "Theme",
  features: "Features",
  retention: "Data Retention",
  residency: "Data Residency",
  "api-keys": "API Keys",
  users: "Users",
  organization: "Organization",
  teams: "Teams",
  setup: "Setup",
  "knowledge-graph": "Knowledge Graph",
  reports: "Reports",
  schedules: "Schedules",
  llm: "LLM Observability",
  prompts: "Prompt Inspector",
  audit: "Audit Logs",
  compliance: "Compliance",
  soc2: "SOC 2",
  iso27001: "ISO 27001",
  gdpr: "GDPR",
  hipaa: "HIPAA",
  sox: "SOX",
};

export function Breadcrumbs() {
  const pathname = usePathname();
  const segments = pathname.split("/").filter(Boolean);

  if (segments.length === 0) return null;

  const crumbs = segments.map((seg, i) => {
    const href = "/" + segments.slice(0, i + 1).join("/");
    const label = LABELS[seg] ?? (seg.match(/^[0-9a-f-]{36}$/i) || seg.startsWith("u-") || seg.startsWith("team-") ? "Detail" : seg);
    return { href, label, last: i === segments.length - 1 };
  });

  return (
    <nav aria-label="Breadcrumb" className="mb-4 flex flex-wrap items-center gap-1 text-sm text-muted-foreground">
      {crumbs.map((crumb, i) => (
        <span key={crumb.href} className="flex items-center gap-1">
          {i > 0 && <ChevronRight className="h-3.5 w-3.5 shrink-0" aria-hidden />}
          {crumb.last ? (
            <span className="font-medium text-foreground">{crumb.label}</span>
          ) : (
            <Link href={crumb.href} className="hover:text-foreground">
              {crumb.label}
            </Link>
          )}
        </span>
      ))}
    </nav>
  );
}
