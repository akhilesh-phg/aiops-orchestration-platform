"use client";

import { useEffect, useState } from "react";

import { Input } from "@aiops/ui";

import { SettingsSection } from "./settings-section";
import { fetchOrg, saveOrg } from "@/lib/api";
import { canEditSettingsGeneral } from "@/lib/rbac";
import { useSession } from "@/lib/session";

export function GeneralSettings() {
  const { user } = useSession();
  const role = user?.role ?? "viewer";
  const readOnly = !canEditSettingsGeneral(role);

  const [name, setName] = useState("");
  const [timezone, setTimezone] = useState("UTC");
  const [language, setLanguage] = useState("en-US");

  useEffect(() => {
    const org = fetchOrg();
    setName(org.name);
    setTimezone(org.timezone);
    setLanguage(org.language);
  }, []);

  const save = () => {
    const org = fetchOrg();
    saveOrg({ ...org, name, timezone, language });
  };

  return (
    <SettingsSection
      title="General"
      description="Organization name, timezone, and language preferences"
      onSave={save}
      readOnly={readOnly}
    >
      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <label className="text-sm font-medium" htmlFor="gen-name">
            Organization name
          </label>
          <Input
            id="gen-name"
            className="mt-1 min-h-11"
            value={name}
            disabled={readOnly}
            onChange={(e) => setName(e.target.value)}
          />
        </div>
        <div>
          <label className="text-sm font-medium" htmlFor="gen-tz">
            Timezone
          </label>
          <select
            id="gen-tz"
            className="mt-1 w-full min-h-11 rounded-md border border-border bg-background px-3 text-sm"
            value={timezone}
            disabled={readOnly}
            onChange={(e) => setTimezone(e.target.value)}
          >
            <option value="UTC">UTC</option>
            <option value="America/New_York">Eastern</option>
            <option value="Europe/London">London</option>
          </select>
        </div>
        <div>
          <label className="text-sm font-medium" htmlFor="gen-lang">
            Language
          </label>
          <select
            id="gen-lang"
            className="mt-1 w-full min-h-11 rounded-md border border-border bg-background px-3 text-sm"
            value={language}
            disabled={readOnly}
            onChange={(e) => setLanguage(e.target.value)}
          >
            <option value="en-US">English (US)</option>
            <option value="en-GB">English (UK)</option>
          </select>
        </div>
      </div>
    </SettingsSection>
  );
}
