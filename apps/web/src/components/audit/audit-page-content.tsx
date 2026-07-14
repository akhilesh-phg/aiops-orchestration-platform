"use client";

import { useCallback, useEffect, useMemo, useState } from "react";

import {
  Badge,
  Button,
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  Input,
} from "@aiops/ui";
import type { AuditEvent } from "@aiops/shared-types";

import { fetchAuditEvents, verifyAuditChain } from "@/lib/api";
import { canExportAudit } from "@/lib/rbac";
import { useSession } from "@/lib/session";

import { ConfidenceBadge } from "../confidence-badge";

export function AuditPageContent() {
  const { user } = useSession();
  const canExport = canExportAudit(user?.role ?? "viewer");

  const [events, setEvents] = useState<AuditEvent[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [outcomeFilter, setOutcomeFilter] = useState("all");
  const [selected, setSelected] = useState<AuditEvent | null>(null);
  const [integrity, setIntegrity] = useState<{
    valid: boolean;
    message: string;
    entries_checked: number;
  } | null>(null);
  const [verifying, setVerifying] = useState(false);

  const load = useCallback(() => {
    fetchAuditEvents(200)
      .then(setEvents)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const filtered = useMemo(() => {
    return events.filter((e) => {
      if (outcomeFilter !== "all" && e.outcome !== outcomeFilter) return false;
      if (search) {
        const q = search.toLowerCase();
        return (
          e.action.toLowerCase().includes(q) ||
          e.actorId.toLowerCase().includes(q) ||
          e.resourceId.toLowerCase().includes(q)
        );
      }
      return true;
    });
  }, [events, search, outcomeFilter]);

  const handleVerify = async () => {
    setVerifying(true);
    try {
      const result = await verifyAuditChain(200);
      setIntegrity(result);
    } catch {
      setIntegrity({ valid: false, message: "Verification unavailable", entries_checked: 0 });
    } finally {
      setVerifying(false);
    }
  };

  const handleExport = () => {
    const blob = new Blob([JSON.stringify(filtered, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `audit-export-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-3">
        <Input
          placeholder="Search audit log…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="max-w-xs"
        />
        <select
          className="rounded-md border border-border bg-background px-3 py-2 text-sm"
          value={outcomeFilter}
          onChange={(e) => setOutcomeFilter(e.target.value)}
        >
          <option value="all">All outcomes</option>
          <option value="success">Success</option>
          <option value="failure">Failure</option>
          <option value="denied">Denied</option>
        </select>
        <Button size="sm" variant="outline" disabled={verifying} onClick={handleVerify}>
          {verifying ? "Verifying…" : "Verify integrity"}
        </Button>
        {integrity ? (
          <Badge variant={integrity.valid ? "success" : "danger"}>
            {integrity.valid ? "Chain valid" : "Chain invalid"} ({integrity.entries_checked})
          </Badge>
        ) : null}
        {canExport ? (
          <Button size="sm" variant="outline" onClick={handleExport}>
            Export JSON
          </Button>
        ) : (
          <Button size="sm" variant="outline" disabled title="Requires admin role">
            Export JSON
          </Button>
        )}
      </div>

      {error ? <p className="text-sm text-muted-foreground">{error}</p> : null}

      <div className="overflow-x-auto rounded-xl border border-border">
        <table className="w-full min-w-[640px] text-left text-sm">
          <thead className="border-b border-border bg-muted/50">
            <tr>
              <th className="px-4 py-3 font-medium">#</th>
              <th className="px-4 py-3 font-medium">Time</th>
              <th className="px-4 py-3 font-medium">Actor</th>
              <th className="px-4 py-3 font-medium">Action</th>
              <th className="px-4 py-3 font-medium">Resource</th>
              <th className="px-4 py-3 font-medium">Outcome</th>
              <th className="px-4 py-3 font-medium">Confidence</th>
            </tr>
          </thead>
          <tbody>
            {filtered.length === 0 && (
              <tr>
                <td colSpan={7} className="px-4 py-8 text-center text-muted-foreground">
                  No audit events
                </td>
              </tr>
            )}
            {filtered.map((e) => (
              <tr
                key={e.id}
                className="cursor-pointer border-b border-border/50 hover:bg-muted/30"
                onClick={() => setSelected(e)}
              >
                <td className="px-4 py-3 font-mono text-xs text-muted-foreground">
                  {e.sequenceNumber}
                </td>
                <td className="whitespace-nowrap px-4 py-3 text-xs">
                  {new Date(e.timestamp).toLocaleString()}
                </td>
                <td className="px-4 py-3">
                  <span className="text-xs text-muted-foreground">{e.actorType}</span>
                  <br />
                  <span className="font-mono text-xs">{truncate(e.actorId, 20)}</span>
                </td>
                <td className="px-4 py-3 font-mono text-xs">{e.action}</td>
                <td className="px-4 py-3 text-xs">
                  {e.resourceType}
                  <br />
                  <span className="text-muted-foreground">{truncate(e.resourceId, 16)}</span>
                </td>
                <td className="px-4 py-3">
                  <OutcomeBadge outcome={e.outcome} />
                </td>
                <td className="px-4 py-3">
                  {e.confidenceScore != null ? (
                    <ConfidenceBadge score={e.confidenceScore} />
                  ) : (
                    <span className="text-muted-foreground">—</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <Dialog open={selected !== null} onOpenChange={() => setSelected(null)}>
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle>Audit event detail</DialogTitle>
          </DialogHeader>
          {selected ? (
            <div className="space-y-3 text-sm">
              <p className="font-mono text-xs">{selected.action}</p>
              <p>
                {selected.actorType}: {selected.actorId}
              </p>
              <p>
                {selected.resourceType} / {selected.resourceId}
              </p>
              <p className="text-xs text-muted-foreground break-all">Hash: {selected.hashChain}</p>
              <pre className="max-h-48 overflow-auto rounded bg-muted/50 p-2 text-xs">
                {JSON.stringify(selected.metadata, null, 2)}
              </pre>
            </div>
          ) : null}
        </DialogContent>
      </Dialog>
    </div>
  );
}

function OutcomeBadge({ outcome }: { outcome: string }) {
  const colors: Record<string, string> = {
    success: "text-emerald-400",
    failure: "text-red-400",
    denied: "text-amber-400",
  };
  return (
    <span className={`text-xs font-medium uppercase ${colors[outcome] ?? ""}`}>{outcome}</span>
  );
}

function truncate(s: string, max: number) {
  return s.length > max ? `${s.slice(0, max)}…` : s;
}
