"use client";

import { useState } from "react";

import { Input } from "@aiops/ui";

import { SettingsSection } from "./settings-section";
import {
  canEditSettingsSecurity,
  canReadSettingsSecurity,
} from "@/lib/rbac";
import { useSession } from "@/lib/session";

export function SecuritySettings() {
  const { user } = useSession();
  const role = user?.role ?? "viewer";
  const readOnly = !canEditSettingsSecurity(role);

  if (!canReadSettingsSecurity(role)) return null;

  const [mfaRequired, setMfaRequired] = useState(true);
  const [sessionTimeout, setSessionTimeout] = useState("30");
  const [ipAllowlist, setIpAllowlist] = useState("");

  return (
    <SettingsSection
      title="Security"
      description="MFA enforcement, session timeout, password policy, and IP allowlist"
      onSave={() => {}}
      readOnly={readOnly}
      saveTooltip="Save security settings (Super Admin only)"
    >
      <div className="space-y-4">
        <label className="flex items-center gap-3 min-h-11">
          <input
            type="checkbox"
            checked={mfaRequired}
            disabled={readOnly}
            onChange={(e) => setMfaRequired(e.target.checked)}
            className="h-5 w-5"
          />
          <span className="text-sm">Require MFA for Admin and Super Admin roles</span>
        </label>
        <div>
          <label className="text-sm font-medium" htmlFor="session-timeout">
            Session timeout (minutes)
          </label>
          <Input
            id="session-timeout"
            type="number"
            className="mt-1 max-w-xs min-h-11"
            value={sessionTimeout}
            disabled={readOnly}
            onChange={(e) => setSessionTimeout(e.target.value)}
          />
        </div>
        <div>
          <label className="text-sm font-medium" htmlFor="ip-allowlist">
            IP allowlist (CIDR, one per line)
          </label>
          <textarea
            id="ip-allowlist"
            className="mt-1 w-full min-h-[88px] rounded-md border border-border bg-background px-3 py-2 text-sm"
            value={ipAllowlist}
            disabled={readOnly}
            onChange={(e) => setIpAllowlist(e.target.value)}
            placeholder="10.0.0.0/8"
          />
        </div>
      </div>
    </SettingsSection>
  );
}
