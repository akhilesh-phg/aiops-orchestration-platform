"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { Button, Card, CardContent, CardHeader, CardTitle, Input } from "@aiops/ui";

import { createConnector, fetchConnectorTypes } from "@/lib/api";
import { canManageConnectors } from "@/lib/rbac";
import { useSession } from "@/lib/session";

export function ConnectorWizard({ connectorId }: { connectorId?: string }) {
  const router = useRouter();
  const { user } = useSession();
  const canManage = canManageConnectors(user?.role ?? "viewer");

  const [step, setStep] = useState(1);
  const [types, setTypes] = useState<string[]>([]);
  const [name, setName] = useState("");
  const [connectorType, setConnectorType] = useState("");
  const [endpoint, setEndpoint] = useState("");
  const [apiKey, setApiKey] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const isEdit = Boolean(connectorId);

  useEffect(() => {
    fetchConnectorTypes()
      .then((t) => {
        setTypes(t);
        if (t.length > 0 && !connectorType) setConnectorType(t[0]);
      })
      .catch(() => setTypes(["github", "jenkins", "pagerduty", "slack"]));
  }, [connectorType]);

  const handleSubmit = async () => {
    if (!canManage) return;
    setSaving(true);
    setError(null);
    try {
      await createConnector({
        name,
        connector_type: connectorType,
        config: { endpoint },
        credentials: apiKey ? { api_key: apiKey } : undefined,
      });
      router.push("/connectors");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to create connector");
    } finally {
      setSaving(false);
    }
  };

  if (!canManage) {
    return (
      <p className="text-sm text-muted-foreground">Connector management requires admin role</p>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">
          {isEdit ? "Connector settings" : "New connector"} — Step {step} of 3
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {step === 1 ? (
          <>
            <label className="block text-sm">
              <span className="font-medium">Name</span>
              <Input className="mt-1" value={name} onChange={(e) => setName(e.target.value)} />
            </label>
            <label className="block text-sm">
              <span className="font-medium">Type</span>
              <select
                className="mt-1 w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
                value={connectorType}
                onChange={(e) => setConnectorType(e.target.value)}
              >
                {types.map((t) => (
                  <option key={t} value={t}>
                    {t}
                  </option>
                ))}
              </select>
            </label>
          </>
        ) : null}

        {step === 2 ? (
          <>
            <label className="block text-sm">
              <span className="font-medium">Endpoint / URL</span>
              <Input
                className="mt-1"
                value={endpoint}
                onChange={(e) => setEndpoint(e.target.value)}
                placeholder="https://api.example.com"
              />
            </label>
            <label className="block text-sm">
              <span className="font-medium">API key (optional)</span>
              <Input
                className="mt-1"
                type="password"
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
              />
            </label>
          </>
        ) : null}

        {step === 3 ? (
          <div className="rounded-lg border border-border bg-muted/30 p-4 text-sm space-y-2">
            <p>
              <span className="text-muted-foreground">Name:</span> {name}
            </p>
            <p>
              <span className="text-muted-foreground">Type:</span> {connectorType}
            </p>
            <p>
              <span className="text-muted-foreground">Endpoint:</span> {endpoint || "—"}
            </p>
          </div>
        ) : null}

        {error ? <p className="text-sm text-red-400">{error}</p> : null}

        <div className="flex gap-2">
          {step > 1 ? (
            <Button variant="outline" onClick={() => setStep((s) => s - 1)}>
              Back
            </Button>
          ) : null}
          {step < 3 ? (
            <Button
              disabled={step === 1 && !name}
              onClick={() => setStep((s) => s + 1)}
            >
              Next
            </Button>
          ) : (
            <Button disabled={saving || !name} onClick={handleSubmit}>
              {saving ? "Saving…" : isEdit ? "Update" : "Create connector"}
            </Button>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
