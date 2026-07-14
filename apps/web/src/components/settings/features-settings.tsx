"use client";

import { useEffect, useState } from "react";

import { Badge } from "@aiops/ui";

import { SettingsSection } from "./settings-section";
import { fetchEnterpriseModules } from "@/lib/api";
import { canEditFeatureGates } from "@/lib/rbac";
import { useSession } from "@/lib/session";

export function FeaturesSettings() {
  const { user } = useSession();
  const readOnly = !canEditFeatureGates(user?.role ?? "viewer");
  const [modules, setModules] = useState<Array<{ id: string; name: string; enabled: boolean }>>([]);

  useEffect(() => {
    fetchEnterpriseModules().then(setModules).catch(() => {});
  }, []);

  return (
    <SettingsSection
      title="Feature gates"
      description="Enable or disable platform modules per deployment"
      readOnly={readOnly}
    >
      <ul className="space-y-2">
        {modules.map((m) => (
          <li
            key={m.id}
            className="flex items-center justify-between rounded-md border border-border px-4 py-3 min-h-11"
          >
            <span className="text-sm font-medium">{m.name}</span>
            <label className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={m.enabled}
                disabled={readOnly}
                onChange={() =>
                  setModules((prev) =>
                    prev.map((x) => (x.id === m.id ? { ...x, enabled: !x.enabled } : x)),
                  )
                }
                className="h-5 w-5"
              />
              <Badge variant={m.enabled ? "default" : "secondary"}>
                {m.enabled ? "enabled" : "disabled"}
              </Badge>
            </label>
          </li>
        ))}
      </ul>
    </SettingsSection>
  );
}
