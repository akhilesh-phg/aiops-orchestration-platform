"use client";

import { useEffect, useState } from "react";

import { Button, Card, CardContent, CardHeader, CardTitle } from "@aiops/ui";

import { fetchLlmInteractions, logPromptInspectorAccess } from "@/lib/api";
import { canViewPromptInspector } from "@/lib/rbac";
import { useSession } from "@/lib/session";

export function PromptInspector() {
  const { user } = useSession();
  const canView = canViewPromptInspector(user?.role ?? "viewer");

  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [rows, setRows] = useState<
    Array<{ id: string; timestamp: string; model: string; agent_id: string | null }>
  >([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!canView) return;
    logPromptInspectorAccess();
    fetchLlmInteractions(50)
      .then((data) =>
        setRows(
          data.map((r) => ({
            id: r.id,
            timestamp: r.timestamp,
            model: r.model,
            agent_id: r.agent_id,
          })),
        ),
      )
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, [canView]);

  if (!canView) {
    return (
      <p className="text-sm text-muted-foreground">Prompt inspector requires admin role</p>
    );
  }

  return (
    <div className="grid gap-4 lg:grid-cols-2">
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Interactions</CardTitle>
        </CardHeader>
        <CardContent>
          {error ? <p className="text-sm text-muted-foreground">{error}</p> : null}
          <ul className="max-h-[60vh] space-y-2 overflow-y-auto">
            {rows.map((row) => (
              <li key={row.id}>
                <button
                  type="button"
                  className={`w-full rounded-lg border px-3 py-2 text-left text-sm transition-colors ${
                    selectedId === row.id
                      ? "border-primary bg-primary/10"
                      : "border-border hover:border-primary/40"
                  }`}
                  onClick={() => setSelectedId(row.id)}
                >
                  <p className="font-mono text-xs">{row.id.slice(0, 8)}…</p>
                  <p className="text-muted-foreground">{row.model}</p>
                </button>
              </li>
            ))}
            {rows.length === 0 && !error ? (
              <p className="text-sm text-muted-foreground">No interactions</p>
            ) : null}
          </ul>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Prompt detail</CardTitle>
        </CardHeader>
        <CardContent>
          {selectedId ? (
            <div className="space-y-3 text-sm">
              <p className="font-mono text-xs text-muted-foreground">ID: {selectedId}</p>
              <p className="text-muted-foreground">
                Full prompt content is redacted in this build. Select an interaction to audit
                access — logged for compliance.
              </p>
              <Button size="sm" variant="outline" onClick={() => logPromptInspectorAccess()}>
                Log access again
              </Button>
            </div>
          ) : (
            <p className="text-sm text-muted-foreground">Select an interaction to inspect</p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
