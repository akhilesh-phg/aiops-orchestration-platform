"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Check, ChevronRight } from "lucide-react";

import { ActionTooltip, Button, Input } from "@aiops/ui";
import type { UserRole } from "@aiops/shared-types";

import { inviteUser, markSetupComplete, saveOrg } from "@/lib/api";

const STEPS = [
  "Org profile",
  "Connect tool",
  "Configure agent",
  "Invite team",
  "Review",
];

export function SetupWizard() {
  const router = useRouter();
  const [step, setStep] = useState(0);
  const [orgName, setOrgName] = useState("");
  const [timezone, setTimezone] = useState("America/New_York");
  const [connector, setConnector] = useState("github");
  const [agentMode, setAgentMode] = useState("advisory");
  const [inviteEmail, setInviteEmail] = useState("");
  const [invited, setInvited] = useState<string[]>([]);

  const next = () => setStep((s) => Math.min(s + 1, STEPS.length - 1));
  const back = () => setStep((s) => Math.max(s - 1, 0));

  const finish = () => {
    saveOrg({
      name: orgName || "My Organization",
      planTier: "Enterprise",
      timezone,
      language: "en-US",
      orgUnits: [],
      teams: [],
    });
    markSetupComplete();
    router.replace("/dashboard");
  };

  const addInvite = () => {
    if (!inviteEmail) return;
    inviteUser(inviteEmail, "operator" as UserRole, []);
    setInvited((prev) => [...prev, inviteEmail]);
    setInviteEmail("");
  };

  return (
    <div className="mx-auto max-w-2xl px-4 py-8 pb-[max(2rem,env(safe-area-inset-bottom))]">
      <h1 className="text-2xl font-bold">Welcome to AIOps</h1>
      <p className="mt-1 text-muted-foreground">Complete setup to launch your platform</p>

      <ol className="mt-8 flex flex-col gap-2 md:flex-row md:gap-0">
        {STEPS.map((label, i) => (
          <li
            key={label}
            className={`flex items-center gap-2 text-sm md:flex-1 ${
              i <= step ? "text-primary" : "text-muted-foreground"
            }`}
          >
            <span
              className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full border text-xs font-bold ${
                i < step
                  ? "border-primary bg-primary text-primary-foreground"
                  : i === step
                    ? "border-primary"
                    : "border-border"
              }`}
            >
              {i < step ? <Check className="h-4 w-4" /> : i + 1}
            </span>
            <span className="hidden sm:inline">{label}</span>
          </li>
        ))}
      </ol>

      <div className="mt-8 rounded-lg border border-border bg-card p-6">
        {step === 0 && (
          <div className="space-y-4">
            <h2 className="text-lg font-semibold">Organization profile</h2>
            <div>
              <label className="text-sm font-medium" htmlFor="setup-org">
                Organization name
              </label>
              <Input
                id="setup-org"
                className="mt-1 min-h-11"
                value={orgName}
                onChange={(e) => setOrgName(e.target.value)}
                placeholder="Acme Corp"
              />
            </div>
            <div>
              <label className="text-sm font-medium" htmlFor="setup-tz">
                Timezone
              </label>
              <select
                id="setup-tz"
                className="mt-1 w-full min-h-11 rounded-md border border-border bg-background px-3 text-sm"
                value={timezone}
                onChange={(e) => setTimezone(e.target.value)}
              >
                <option value="America/New_York">Eastern (US)</option>
                <option value="America/Los_Angeles">Pacific (US)</option>
                <option value="Europe/London">London</option>
                <option value="Asia/Tokyo">Tokyo</option>
              </select>
            </div>
          </div>
        )}

        {step === 1 && (
          <div className="space-y-4">
            <h2 className="text-lg font-semibold">Connect your first tool</h2>
            <p className="text-sm text-muted-foreground">
              We recommend GitHub or Kubernetes to get started quickly
            </p>
            {["github", "kubernetes", "pagerduty"].map((c) => (
              <label
                key={c}
                className={`flex cursor-pointer items-center gap-3 rounded-lg border p-4 min-h-11 ${
                  connector === c ? "border-primary bg-primary/10" : "border-border"
                }`}
              >
                <input
                  type="radio"
                  name="connector"
                  value={c}
                  checked={connector === c}
                  onChange={() => setConnector(c)}
                />
                <span className="capitalize">{c}</span>
              </label>
            ))}
          </div>
        )}

        {step === 2 && (
          <div className="space-y-4">
            <h2 className="text-lg font-semibold">Configure your first agent</h2>
            <p className="text-sm text-muted-foreground">
              Start in Advisory mode — the agent observes and recommends only
            </p>
            <select
              className="w-full min-h-11 rounded-md border border-border bg-background px-3 text-sm"
              value={agentMode}
              onChange={(e) => setAgentMode(e.target.value)}
            >
              <option value="advisory">Advisory (recommended)</option>
              <option value="supervised">Supervised</option>
            </select>
          </div>
        )}

        {step === 3 && (
          <div className="space-y-4">
            <h2 className="text-lg font-semibold">Invite your team</h2>
            <div className="flex gap-2">
              <Input
                type="email"
                className="min-h-11 flex-1"
                placeholder="colleague@company.com"
                value={inviteEmail}
                onChange={(e) => setInviteEmail(e.target.value)}
              />
              <ActionTooltip label="Send invite email">
                <Button className="min-h-11 min-w-11" onClick={addInvite}>
                  Add
                </Button>
              </ActionTooltip>
            </div>
            {invited.length > 0 && (
              <ul className="text-sm text-muted-foreground">
                {invited.map((e) => (
                  <li key={e}>Invited: {e}</li>
                ))}
              </ul>
            )}
          </div>
        )}

        {step === 4 && (
          <div className="space-y-3 text-sm">
            <h2 className="text-lg font-semibold">Review & launch</h2>
            <p>
              <strong>Organization:</strong> {orgName || "My Organization"} ({timezone})
            </p>
            <p>
              <strong>Connector:</strong> {connector}
            </p>
            <p>
              <strong>Agent mode:</strong> {agentMode}
            </p>
            <p>
              <strong>Invites sent:</strong> {invited.length}
            </p>
          </div>
        )}
      </div>

      <div className="mt-6 flex justify-between gap-2">
        <ActionTooltip label="Go to previous setup step">
          <Button variant="outline" className="min-h-11" onClick={back} disabled={step === 0}>
            Back
          </Button>
        </ActionTooltip>
        {step < STEPS.length - 1 ? (
          <ActionTooltip label="Continue to next setup step">
            <Button className="min-h-11" onClick={next}>
              Continue
              <ChevronRight className="ml-1 h-4 w-4" />
            </Button>
          </ActionTooltip>
        ) : (
          <ActionTooltip label="Complete setup and go to dashboard">
            <Button className="min-h-11" onClick={finish}>
              Go to Dashboard
            </Button>
          </ActionTooltip>
        )}
      </div>
    </div>
  );
}
