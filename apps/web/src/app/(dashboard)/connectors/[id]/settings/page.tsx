"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";

import { Badge, Button, Card, CardContent, CardHeader, CardTitle } from "@aiops/ui";
import type { Connector } from "@aiops/shared-types";

import { fetchConnector, testConnector } from "@/lib/api";
import { canManageConnectors } from "@/lib/rbac";
import { useSession } from "@/lib/session";

export default function ConnectorSettingsPage() {
  const params = useParams();
  const id = String(params.id);
  const { user } = useSession();
  const canManage = canManageConnectors(user?.role ?? "viewer");

  const [connector, setConnector] = useState<Connector | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [testing, setTesting] = useState(false);

  useEffect(() => {
    fetchConnector(id)
      .then(setConnector)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, [id]);

  const handleTest = async () => {
    setTesting(true);
    try {
      await testConnector(id);
    } finally {
      setTesting(false);
    }
  };

  if (error) return <p className="text-sm text-muted-foreground">{error}</p>;
  if (!connector) return <p className="text-sm text-muted-foreground">Loading…</p>;

  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">{connector.name}</h2>
        <p className="mt-1 text-muted-foreground">{connector.connectorType}</p>
      </section>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Configuration</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex flex-wrap gap-2">
            <Badge variant={connector.enabled ? "success" : "secondary"}>
              {connector.enabled ? "Enabled" : "Disabled"}
            </Badge>
            {connector.lastHealthStatus ? (
              <Badge variant="outline">Health: {connector.lastHealthStatus}</Badge>
            ) : null}
          </div>
          <pre className="overflow-x-auto rounded-lg bg-muted/50 p-3 text-xs">
            {JSON.stringify(connector.config, null, 2)}
          </pre>
          {canManage ? (
            <Button size="sm" disabled={testing} onClick={handleTest}>
              {testing ? "Testing…" : "Test connection"}
            </Button>
          ) : (
            <p className="text-xs text-muted-foreground">Settings changes require admin role</p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
