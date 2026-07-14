"use client";

import { useState } from "react";

import { Input } from "@aiops/ui";

import { SettingsSection } from "./settings-section";
import { canEditSettingsGeneral } from "@/lib/rbac";
import { useSession } from "@/lib/session";

export function NotificationsSettings() {
  const { user } = useSession();
  const readOnly = !canEditSettingsGeneral(user?.role ?? "viewer");

  const [slackChannel, setSlackChannel] = useState("#aiops-alerts");
  const [emailDigest, setEmailDigest] = useState("daily");

  return (
    <SettingsSection
      title="Notifications"
      description="Slack channel, email digest, and alert routing"
      onSave={() => {}}
      readOnly={readOnly}
    >
      <div className="space-y-4">
        <div>
          <label className="text-sm font-medium" htmlFor="slack-ch">
            Slack channel
          </label>
          <Input
            id="slack-ch"
            className="mt-1 min-h-11"
            value={slackChannel}
            disabled={readOnly}
            onChange={(e) => setSlackChannel(e.target.value)}
          />
        </div>
        <div>
          <label className="text-sm font-medium" htmlFor="email-digest">
            Email digest frequency
          </label>
          <select
            id="email-digest"
            className="mt-1 w-full max-w-xs min-h-11 rounded-md border border-border bg-background px-3 text-sm"
            value={emailDigest}
            disabled={readOnly}
            onChange={(e) => setEmailDigest(e.target.value)}
          >
            <option value="off">Off</option>
            <option value="daily">Daily</option>
            <option value="weekly">Weekly</option>
          </select>
        </div>
      </div>
    </SettingsSection>
  );
}
