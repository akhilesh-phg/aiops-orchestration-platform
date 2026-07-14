"use client";

import { useEffect, useState } from "react";

import { SettingsSection } from "./settings-section";
import { fetchRetentionPolicies } from "@/lib/api";
import { canEditRetention } from "@/lib/rbac";
import { useSession } from "@/lib/session";

export function RetentionSettings() {
  const { user } = useSession();
  const readOnly = !canEditRetention(user?.role ?? "viewer");
  const [policies, setPolicies] = useState<Array<{ category: string; retention_days: number }>>([]);

  useEffect(() => {
    fetchRetentionPolicies().then(setPolicies).catch(() => {});
  }, []);

  return (
    <SettingsSection
      title="Data retention"
      description="Retention policies per data type (audit logs, LLM interactions, etc.)"
      readOnly={readOnly}
    >
      <ul className="space-y-2">
        {policies.map((p) => (
          <li
            key={p.category}
            className="flex flex-wrap items-center justify-between gap-2 rounded-md bg-muted px-4 py-3 text-sm min-h-11"
          >
            <span className="font-medium capitalize">{p.category.replace(/_/g, " ")}</span>
            <span className="text-muted-foreground">{p.retention_days} days</span>
          </li>
        ))}
      </ul>
    </SettingsSection>
  );
}
