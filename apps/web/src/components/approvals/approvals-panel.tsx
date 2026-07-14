"use client";

import { useCallback, useEffect, useMemo, useState } from "react";

import {
  Badge,
  Button,
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  Input,
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from "@aiops/ui";
import type { ApprovalItem } from "@aiops/shared-types";

import { approveTask, fetchApprovals, rejectTask } from "@/lib/api";
import { canApprove } from "@/lib/rbac";
import { useSession } from "@/lib/session";

import { ConfidenceBadge } from "../confidence-badge";

type TabFilter = "pending" | "approved" | "rejected" | "all";

export function ApprovalsPanel() {
  const { user } = useSession();
  const role = user?.role ?? "viewer";
  const mayApprove = canApprove(role);

  const [items, setItems] = useState<ApprovalItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loadingId, setLoadingId] = useState<string | null>(null);
  const [tab, setTab] = useState<TabFilter>("pending");
  const [selected, setSelected] = useState<ApprovalItem | null>(null);
  const [detailOpen, setDetailOpen] = useState(false);
  const [actionModal, setActionModal] = useState<"approve" | "reject" | "modify" | null>(null);
  const [reason, setReason] = useState("");

  const load = useCallback(() => {
    fetchApprovals()
      .then(setItems)
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load"));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const filtered = useMemo(() => {
    if (tab === "all") return items;
    if (tab === "pending") {
      return items.filter(
        (i) => i.status === "awaiting_approval" || i.status === "pending",
      );
    }
    return items.filter((i) => i.status === tab);
  }, [items, tab]);

  const openDetail = (item: ApprovalItem) => {
    setSelected(item);
    setDetailOpen(true);
  };

  const handleApprove = async () => {
    if (!selected || !mayApprove) return;
    setLoadingId(selected.id);
    try {
      await approveTask(selected.id);
      setActionModal(null);
      setDetailOpen(false);
      load();
    } finally {
      setLoadingId(null);
    }
  };

  const handleReject = async () => {
    if (!selected || !mayApprove) return;
    setLoadingId(selected.id);
    try {
      await rejectTask(selected.id, reason || "Rejected from approval queue");
      setActionModal(null);
      setDetailOpen(false);
      setReason("");
      load();
    } finally {
      setLoadingId(null);
    }
  };

  const handleModify = async () => {
    if (!selected || !mayApprove) return;
    setLoadingId(selected.id);
    try {
      await rejectTask(selected.id, `Modified: ${reason || "Changes requested"}`);
      setActionModal(null);
      setDetailOpen(false);
      setReason("");
      load();
    } finally {
      setLoadingId(null);
    }
  };

  return (
    <div className="space-y-4">
      <Tabs value={tab} onValueChange={(v: string) => setTab(v as TabFilter)}>
        <TabsList>
          <TabsTrigger value="pending">Pending</TabsTrigger>
          <TabsTrigger value="approved">Approved</TabsTrigger>
          <TabsTrigger value="rejected">Rejected</TabsTrigger>
          <TabsTrigger value="all">All</TabsTrigger>
        </TabsList>

        <TabsContent value={tab}>
          {error ? <p className="text-sm text-muted-foreground">{error}</p> : null}
          {filtered.length === 0 ? (
            <div className="rounded-xl border border-border bg-card px-6 py-12 text-center">
              <p className="text-muted-foreground">No {tab === "all" ? "" : tab} approvals</p>
            </div>
          ) : (
            <ul className="space-y-3">
              {filtered.map((item) => (
                <li
                  key={item.id}
                  className="cursor-pointer rounded-xl border border-border bg-card p-4 transition-colors hover:border-primary/40"
                  onClick={() => openDetail(item)}
                >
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
                    <div className="flex items-center gap-2">
                      {item.confidenceScore != null ? (
                        <ConfidenceBadge score={item.confidenceScore} level={item.riskLevel} />
                      ) : null}
                      <Badge variant="outline" className="capitalize">
                        {item.status.replace(/_/g, " ")}
                      </Badge>
                    </div>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </TabsContent>
      </Tabs>

      {detailOpen && selected ? (
        <div className="fixed inset-0 z-50 flex justify-end">
          <div
            className="absolute inset-0 bg-black/60"
            onClick={() => setDetailOpen(false)}
          />
          <div className="relative z-10 flex h-full w-full max-w-md flex-col border-l border-border bg-card shadow-xl">
            <div className="flex items-center justify-between border-b border-border p-4">
              <h3 className="font-semibold">Approval detail</h3>
              <Button variant="ghost" size="sm" onClick={() => setDetailOpen(false)}>
                Close
              </Button>
            </div>
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              <p className="font-medium">
                {selected.agentName} — {String(selected.recommendation?.title ?? "Task")}
              </p>
              <p className="font-mono text-xs text-muted-foreground">Task: {selected.id}</p>
              {selected.recommendation?.message ? (
                <p className="text-sm">{String(selected.recommendation.message)}</p>
              ) : null}
              <pre className="overflow-x-auto rounded-lg bg-muted/50 p-3 text-xs">
                {JSON.stringify(selected.input, null, 2)}
              </pre>
            </div>
            <div className="border-t border-border p-4 flex flex-wrap gap-2">
              <Button
                size="sm"
                disabled={!mayApprove || loadingId === selected.id}
                onClick={() => setActionModal("approve")}
              >
                Approve
              </Button>
              <Button
                size="sm"
                variant="outline"
                disabled={!mayApprove || loadingId === selected.id}
                onClick={() => setActionModal("reject")}
              >
                Reject
              </Button>
              <Button
                size="sm"
                variant="outline"
                disabled={!mayApprove || loadingId === selected.id}
                onClick={() => setActionModal("modify")}
              >
                Modify
              </Button>
              {!mayApprove ? (
                <p className="w-full text-xs text-muted-foreground">Requires operator role</p>
              ) : null}
            </div>
          </div>
        </div>
      ) : null}

      <Dialog open={actionModal !== null} onOpenChange={() => setActionModal(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle className="capitalize">{actionModal}</DialogTitle>
            <DialogDescription>
              {actionModal === "approve"
                ? "Confirm approval for this agent action."
                : actionModal === "reject"
                  ? "Provide a reason for rejection."
                  : "Request modifications before re-approval."}
            </DialogDescription>
          </DialogHeader>
          {actionModal !== "approve" ? (
            <Input
              placeholder="Reason or modification notes"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
            />
          ) : null}
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setActionModal(null)}>
              Cancel
            </Button>
            <Button
              disabled={loadingId === selected?.id}
              onClick={() => {
                if (actionModal === "approve") handleApprove();
                else if (actionModal === "reject") handleReject();
                else handleModify();
              }}
            >
              Confirm
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
