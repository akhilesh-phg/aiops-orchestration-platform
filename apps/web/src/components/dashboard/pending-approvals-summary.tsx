"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { ActionTooltip, Button, Card, CardContent, CardHeader, CardTitle } from "@aiops/ui";
import type { ApprovalItem } from "@aiops/shared-types";

import { approveTask, fetchApprovals } from "@/lib/api";
import { useSession } from "@/lib/session";
import { canApprove } from "@/lib/rbac";

import { ConfidenceBadge } from "../confidence-badge";

export function PendingApprovalsSummary() {
  const { user } = useSession();
  const [items, setItems] = useState<ApprovalItem[]>([]);
  const role = user?.role ?? "viewer";
  const canApproveAction = canApprove(role);

  useEffect(() => {
    fetchApprovals()
      .then((all) => setItems(all.filter((i) => i.status === "pending").slice(0, 3)))
      .catch(() => {});
  }, []);

  const handleApprove = async (id: string) => {
    await approveTask(id);
    setItems((prev) => prev.filter((i) => i.id !== id));
  };

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-base">Pending Approvals</CardTitle>
        <Link href="/approvals" className="text-xs text-primary hover:underline">
          Review all
        </Link>
      </CardHeader>
      <CardContent className="space-y-3">
        {items.length === 0 && (
          <p className="text-sm text-muted-foreground">No pending approvals</p>
        )}
        {items.map((item) => (
          <div key={item.id} className="rounded-lg border border-border p-3">
            <div className="flex items-start justify-between gap-2">
              <p className="text-sm font-medium line-clamp-2">
                {String(item.recommendation?.title ?? "Approval required")}
              </p>
              {item.confidenceScore != null && (
                <ConfidenceBadge score={item.confidenceScore} level={item.riskLevel} />
              )}
            </div>
            <p className="mt-1 text-xs text-muted-foreground">{item.agentName}</p>
            <div className="mt-2 flex gap-2">
              <ActionTooltip
                label="Approve this agent action"
                disabled={!canApproveAction}
                disabledReason="Viewer role cannot approve actions"
              >
                <Button
                  size="sm"
                  disabled={!canApproveAction}
                  onClick={() => handleApprove(item.id)}
                >
                  Approve
                </Button>
              </ActionTooltip>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}
