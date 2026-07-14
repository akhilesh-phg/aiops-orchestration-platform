"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";

import { Badge, Button } from "@aiops/ui";
import type { Connector } from "@aiops/shared-types";

import { fetchConnectors, testConnector } from "@/lib/api";
import { canManageConnectors, canViewConnectors } from "@/lib/rbac";
import { useSession } from "@/lib/session";

export function ConnectorsList() {
  const { user } = useSession();
  const role = user?.role ?? "viewer";
  const canView = canViewConnectors(role);
  const canManage = canManageConnectors(role);

  const [connectors, setConnectors] = useState<Connector[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [testingId, setTestingId] = useState<string | null>(null);

  const load = useCallback(() => {
    if (!canView) return;
    fetchConnectors()
      .then(setConnectors)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, [canView]);

  useEffect(() => {
    load();
  }, [load]);

  const handleTest = async (id: string) => {
    setTestingId(id);
    try {
      await testConnector(id);
      load();
    } catch {
      /* test may fail */
    } finally {
      setTestingId(null);
    }
  };

  if (!canView) {
    return (
      <p className="text-sm text-muted-foreground">Connectors require operator role or higher</p>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <p className="text-sm text-muted-foreground">
          {connectors.length} connector{connectors.length === 1 ? "" : "s"} configured
        </p>
        {canManage ? (
          <Button size="sm" asChild>
            <Link href="/connectors/new">Add connector</Link>
          </Button>
        ) : null}
      </div>

      {error ? <p className="text-sm text-muted-foreground">{error}</p> : null}

      <ul className="space-y-3">
        {connectors.map((c) => (
          <li
            key={c.id}
            className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-border bg-card p-4"
          >
            <div>
              <p className="font-semibold">{c.name}</p>
              <p className="text-sm text-muted-foreground">{c.connectorType}</p>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <Badge variant={c.enabled ? "success" : "secondary"}>
                {c.enabled ? "Enabled" : "Disabled"}
              </Badge>
              {c.lastHealthStatus ? (
                <Badge variant="outline">{c.lastHealthStatus}</Badge>
              ) : null}
              <Button
                size="sm"
                variant="outline"
                disabled={testingId === c.id}
                onClick={() => handleTest(c.id)}
              >
                Test
              </Button>
              {canManage ? (
                <Button size="sm" variant="outline" asChild>
                  <Link href={`/connectors/${c.id}/settings`}>Settings</Link>
                </Button>
              ) : null}
            </div>
          </li>
        ))}
        {connectors.length === 0 && !error ? (
          <li className="rounded-xl border border-border bg-card px-6 py-12 text-center text-muted-foreground">
            No connectors yet
          </li>
        ) : null}
      </ul>
    </div>
  );
}
