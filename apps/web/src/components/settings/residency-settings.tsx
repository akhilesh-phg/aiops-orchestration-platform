"use client";

import { useEffect, useState } from "react";

import { SettingsSection } from "./settings-section";
import { fetchResidency, updateResidency } from "@/lib/api";
import { canEditResidency } from "@/lib/rbac";
import { useSession } from "@/lib/session";

export function ResidencySettings() {
  const { user } = useSession();
  const readOnly = !canEditResidency(user?.role ?? "viewer");
  const [region, setRegion] = useState("us-east-1");
  const [llmEgress, setLlmEgress] = useState(true);

  useEffect(() => {
    fetchResidency()
      .then((r) => {
        setRegion(String(r.primary_region ?? "us-east-1"));
        setLlmEgress(Boolean(r.llm_egress_allowed ?? true));
      })
      .catch(() => {});
  }, []);

  const save = async () => {
    await updateResidency({
      primary_region: region,
      llm_egress_allowed: llmEgress,
    });
  };

  return (
    <SettingsSection
      title="Data residency"
      description="Configure allowed regions — data never leaves selected geography"
      onSave={save}
      readOnly={readOnly}
    >
      <div className="space-y-4">
        <div>
          <label className="text-sm font-medium" htmlFor="residency-region">
            Primary region
          </label>
          <select
            id="residency-region"
            className="mt-1 w-full max-w-md min-h-11 rounded-md border border-border bg-background px-3 text-sm"
            value={region}
            disabled={readOnly}
            onChange={(e) => setRegion(e.target.value)}
          >
            <option value="us-east-1">US East</option>
            <option value="eu-west-1">EU West</option>
            <option value="ap-southeast-1">AP Southeast</option>
          </select>
        </div>
        <label className="flex items-center gap-3 min-h-11">
          <input
            type="checkbox"
            checked={llmEgress}
            disabled={readOnly}
            onChange={(e) => setLlmEgress(e.target.checked)}
            className="h-5 w-5"
          />
          <span className="text-sm">Allow LLM egress to cloud providers</span>
        </label>
      </div>
    </SettingsSection>
  );
}
