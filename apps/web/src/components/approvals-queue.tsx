"use client";

import { useCallback, useEffect, useState } from "react";

import { Button } from "@aiops/ui";
import type { ApprovalItem } from "@aiops/shared-types";

import { approveTask, fetchApprovals, rejectTask } from "@/lib/api";

import { ConfidenceBadge } from "./confidence-badge";

export function ApprovalsQueue() {
  const [items, setItems] = useState<ApprovalItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loadingId, setLoadingId] = useState<string | null>(null);

  const load = useCallback(() => {
    fetchApprovals()
      .then(setItems)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleApprove = async (id: string) => {
    setLoadingId(id);
    try {
      await approveTask(id);
      load();
    } finally {
      setLoadingId(null);
    }
  };

  const handleReject = async (id: string) => {
    setLoadingId(id);
    try {
      await rejectTask(id, "Rejected from dashboard");
      load();
    } finally {
      setLoadingId(null);
    }
  };

  if (error) return <p className="text-sm text-muted-foreground">{error}</p>;

  if (items.length === 0) {
    return (
      <div className="rounded-xl border border-border bg-card px-6 py-12 text-center">
        <p className="text-muted-foreground">No pending approvals</p>
      </div>
    );
  }

  return (
    <ul className="space-y-4">
      {items.map((item) => (
        <li key={item.id} className="rounded-xl border border-border bg-card p-5">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <h3 className="font-semibold">
                {item.agentName ?? "Agent"} —{" "}
                {String(item.recommendation?.title ?? "Approval required")}
              </h3>
              <p className="mt-1 text-sm text-muted-foreground">
                {item.agentType} · Risk: {item.riskLevel ?? "unknown"}
              </p>
            </div>
            {item.confidenceScore != null && (
              <ConfidenceBadge score={item.confidenceScore} level={item.riskLevel} />
            )}
          </div>
          <p className="mt-3 font-mono text-xs text-muted-foreground">Task: {item.id}</p>
          {item.recommendation?.message ? (
            <p className="mt-2 text-sm">{String(item.recommendation.message)}</p>
          ) : null}
          <div className="mt-4 flex flex-wrap gap-2">
            <Button
              size="sm"
              disabled={loadingId === item.id}
              onClick={() => handleApprove(item.id)}
            >
              Approve
            </Button>
            <Button
              size="sm"
              variant="outline"
              disabled={loadingId === item.id}
              onClick={() => handleReject(item.id)}
            >
              Reject
            </Button>
          </div>
        </li>
      ))}
    </ul>
  );
}
