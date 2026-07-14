"use client";

import { useState } from "react";
import { Button, Switch } from "@aiops/ui";
import { useSession } from "@/lib/session";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function DecisionsPage() {
  const { user } = useSession();
  const subjectId = user?.email ?? "";
  const [optedOut, setOptedOut] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  async function toggleOptOut(checked: boolean) {
    const headers = {
      Authorization: `Bearer ${localStorage.getItem("token") ?? ""}`,
      "Content-Type": "application/json",
    };
    if (checked) {
      await fetch(`${API_URL}/api/v1/subjects/${encodeURIComponent(subjectId)}/opt-out`, {
        method: "POST",
        headers,
      });
      setMessage("You have opted out of automated decisions. Agent actions will require human approval.");
    } else {
      await fetch(`${API_URL}/api/v1/subjects/${encodeURIComponent(subjectId)}/opt-out`, {
        method: "DELETE",
        headers,
      });
      setMessage("Opt-out revoked.");
    }
    setOptedOut(checked);
  }

  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Automated decisions</h2>
        <p className="mt-1 text-muted-foreground">
          GDPR Art. 22 — view explanations, contest decisions, and opt out of solely automated processing.
        </p>
      </section>

      <div className="rounded-lg border p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="font-medium">Opt out of automated decisions</p>
            <p className="text-sm text-muted-foreground">
              When enabled, agents cannot take autonomous actions affecting you without human review.
            </p>
          </div>
          <Switch checked={optedOut} onCheckedChange={toggleOptOut} />
        </div>
        {message && <p className="mt-4 text-sm text-muted-foreground">{message}</p>}
      </div>

      <p className="text-sm text-muted-foreground">
        To contest a specific decision, use{" "}
        <code>POST /api/v1/decisions/&#123;id&#125;/contest</code> or contact your DPO.
      </p>
    </div>
  );
}
