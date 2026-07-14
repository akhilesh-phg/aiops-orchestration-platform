"use client";

import { useEffect, useState } from "react";

import type { AuditEvent } from "@aiops/shared-types";

import { fetchAuditEvents } from "@/lib/api";

import { ConfidenceBadge } from "./confidence-badge";

export function AuditLogTable() {
  const [events, setEvents] = useState<AuditEvent[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchAuditEvents(100)
      .then(setEvents)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, []);

  if (error) {
    return <p className="text-sm text-muted-foreground">{error}</p>;
  }

  return (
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
          {events.length === 0 && (
            <tr>
              <td colSpan={7} className="px-4 py-8 text-center text-muted-foreground">
                No audit events yet
              </td>
            </tr>
          )}
          {events.map((e) => (
            <tr key={e.id} className="border-b border-border/50 hover:bg-muted/30">
              <td className="px-4 py-3 font-mono text-xs text-muted-foreground">
                {e.sequenceNumber}
              </td>
              <td className="px-4 py-3 whitespace-nowrap text-xs">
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
