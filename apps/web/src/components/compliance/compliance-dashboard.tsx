"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { Download, FileCheck, Plus, RefreshCw, ShieldCheck, Users } from "lucide-react";

import {
  ActionTooltip,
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

import { PermissionButton } from "@/components/rbac/permission-button";
import { ResponsiveTable } from "@/components/layout/responsive-table";
import {
  collectComplianceEvidence,
  createDSR,
  exportComplianceEvidence,
  fetchComplianceDashboard,
  fetchComplianceEvidence,
  fetchDSRRequests,
  generateAccessReview,
  processDSR,
  type AccessReviewReport,
  type ComplianceDashboard,
  type DSRRequest,
  type EvidenceItem,
} from "@/lib/api";
import {
  canGenerateAccessReview,
  canManageCompliance,
} from "@/lib/rbac";
import { useSession } from "@/lib/session";

const FRAMEWORKS = [
  { id: "soc2", label: "SOC 2 Type II", color: "text-blue-400" },
  { id: "iso27001", label: "ISO 27001", color: "text-emerald-400" },
  { id: "gdpr", label: "GDPR", color: "text-violet-400" },
  { id: "hipaa", label: "HIPAA", color: "text-rose-400" },
  { id: "sox", label: "SOX", color: "text-amber-400" },
  { id: "pci_dss", label: "PCI DSS", color: "text-orange-400" },
  { id: "nist_800_53", label: "NIST 800-53", color: "text-slate-400" },
  { id: "eu_ai_act", label: "EU AI Act", color: "text-cyan-400" },
];

export function ComplianceDashboardPanel() {
  const { user } = useSession();
  const role = user?.role ?? "viewer";
  const canManage = canManageCompliance(role);

  const [dashboard, setDashboard] = useState<ComplianceDashboard | null>(null);
  const [evidence, setEvidence] = useState<EvidenceItem[]>([]);
  const [dsrRequests, setDsrRequests] = useState<DSRRequest[]>([]);
  const [accessReviews, setAccessReviews] = useState<AccessReviewReport[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [dsrOpen, setDsrOpen] = useState(false);
  const [dsrEmail, setDsrEmail] = useState("");
  const [dsrType, setDsrType] = useState("access");
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [dash, ev, dsr] = await Promise.all([
        fetchComplianceDashboard(),
        fetchComplianceEvidence().catch(() => []),
        fetchDSRRequests(),
      ]);
      setDashboard(dash);
      setEvidence(ev);
      setDsrRequests(dsr);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load compliance data");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleCollect = async () => {
    setBusy(true);
    try {
      await collectComplianceEvidence();
      await load();
    } finally {
      setBusy(false);
    }
  };

  const handleExport = async () => {
    setBusy(true);
    try {
      await exportComplianceEvidence();
    } finally {
      setBusy(false);
    }
  };

  const handleNewDsr = async () => {
    if (!dsrEmail) return;
    setBusy(true);
    try {
      await createDSR(dsrEmail, dsrType);
      setDsrEmail("");
      setDsrOpen(false);
      await load();
    } finally {
      setBusy(false);
    }
  };

  const handleAccessReview = async () => {
    setBusy(true);
    try {
      const report = await generateAccessReview();
      setAccessReviews((prev) => [report, ...prev]);
    } finally {
      setBusy(false);
    }
  };

  const handleProcessDsr = async (id: string) => {
    setBusy(true);
    try {
      await processDSR(id);
      await load();
    } finally {
      setBusy(false);
    }
  };

  if (loading) {
    return <p className="text-sm text-muted-foreground">Loading compliance dashboard…</p>;
  }

  if (error) {
    return (
      <div className="rounded-lg border border-destructive/50 bg-destructive/10 p-4 text-sm">
        {error}
      </div>
    );
  }

  if (!dashboard) return null;

  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <ScoreCard label="Overall compliance" value={`${dashboard.overallScore}%`} />
        <ScoreCard
          label="Evidence collected"
          value={`${dashboard.evidenceCollected} / ${dashboard.evidenceTotal}`}
        />
        <ScoreCard label="Pending DSRs" value={String(dashboard.pendingDsrCount)} />
        <ScoreCard
          label="Controls"
          value={dashboard.sodEnabled ? "SoD on" : "SoD off"}
          sub={`PII sanitizer ${dashboard.promptSanitizerEnabled ? "on" : "off"}`}
        />
      </div>

      <section>
        <h3 className="text-sm font-semibold uppercase tracking-wide text-muted-foreground">
          Frameworks
        </h3>
        <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
          {FRAMEWORKS.map((fw) => {
            const score = dashboard.frameworks[fw.id] ?? 0;
            return (
              <ActionTooltip key={fw.id} label={`View ${fw.label} control mapping`}>
                <Link
                  href={fw.id === "eu_ai_act" ? "/compliance/eu_ai_act" : `/compliance/${fw.id}`}
                  className="group rounded-lg border border-border bg-card p-4 transition-colors hover:border-primary/50 hover:bg-muted/30"
                >
                  <div className="flex items-center justify-between">
                    <ShieldCheck className={`h-5 w-5 ${fw.color}`} />
                    <span className="text-lg font-bold">{score}%</span>
                  </div>
                  <p className="mt-2 text-sm font-medium">{fw.label}</p>
                  <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-muted">
                    <div
                      className="h-full rounded-full bg-primary transition-all"
                      style={{ width: `${score}%` }}
                    />
                  </div>
                </Link>
              </ActionTooltip>
            );
          })}
        </div>
      </section>

      <section className="rounded-lg border border-border p-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="font-semibold">Evidence collection</h3>
          <div className="flex flex-wrap gap-2">
            <PermissionButton
              minRole="admin"
              label="Run automated evidence collection from platform subsystems"
              size="sm"
              variant="outline"
              onClick={handleCollect}
              disabled={busy || !canManage}
            >
              <RefreshCw className="h-4 w-4" />
              Collect
            </PermissionButton>
            <PermissionButton
              minRole="admin"
              label="Export evidence bundle as PDF for auditors"
              size="sm"
              onClick={handleExport}
              disabled={busy || !canManage}
            >
              <Download className="h-4 w-4" />
              Export Evidence
            </PermissionButton>
          </div>
        </div>
        <ResponsiveTable
          columns={[
            {
              key: "type",
              header: "Type",
              primary: true,
              render: (r) => <span className="font-medium">{r.type}</span>,
            },
            { key: "source", header: "Source", render: (r) => r.source },
            {
              key: "status",
              header: "Status",
              render: (r) => (
                <Badge variant={r.status === "collected" ? "default" : "secondary"}>
                  {r.status}
                </Badge>
              ),
            },
            { key: "summary", header: "Summary", render: (r) => r.summary },
          ]}
          rows={evidence}
          rowKey={(r) => r.id}
          emptyMessage="No evidence items yet — run Collect to gather audit artifacts"
        />
      </section>

      <Tabs defaultValue="dsr">
        <TabsList className="flex-wrap">
          <TabsTrigger value="dsr">Data subject requests</TabsTrigger>
          <TabsTrigger value="reviews">Access reviews</TabsTrigger>
        </TabsList>

        <TabsContent value="dsr" className="mt-4 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <p className="text-sm text-muted-foreground">
              GDPR workflows for access, erasure, and portability requests
            </p>
            <PermissionButton
              minRole="admin"
              label="Create a new data subject request"
              size="sm"
              onClick={() => setDsrOpen(true)}
              hideWhenDenied
            >
              <Plus className="h-4 w-4" />
              New DSR
            </PermissionButton>
          </div>
          <ResponsiveTable
            columns={[
              {
                key: "email",
                header: "Subject",
                primary: true,
                render: (r) => r.subjectEmail,
              },
              { key: "type", header: "Type", render: (r) => r.requestType },
              {
                key: "status",
                header: "Status",
                render: (r) => <Badge>{r.status}</Badge>,
              },
              {
                key: "actions",
                header: "Actions",
                render: (r) =>
                  r.status === "pending" && canManage ? (
                    <ActionTooltip label="Process this DSR workflow">
                      <Button
                        size="sm"
                        variant="outline"
                        className="min-h-11 min-w-11"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleProcessDsr(r.id);
                        }}
                        disabled={busy}
                      >
                        Process
                      </Button>
                    </ActionTooltip>
                  ) : (
                    "—"
                  ),
              },
            ]}
            rows={dsrRequests}
            rowKey={(r) => r.id}
            emptyMessage="No data subject requests"
          />
        </TabsContent>

        <TabsContent value="reviews" className="mt-4 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <p className="text-sm text-muted-foreground">
              Quarterly RBAC access review reports (SOX / SOC 2)
            </p>
            <PermissionButton
              minRole="super_admin"
              label="Generate quarterly access review report"
              size="sm"
              onClick={handleAccessReview}
              disabled={busy || !canGenerateAccessReview(role)}
              disabledReason="Super Admin role required to generate access reviews"
            >
              <Users className="h-4 w-4" />
              Generate Review
            </PermissionButton>
          </div>
          <ResponsiveTable
            columns={[
              { key: "period", header: "Period", primary: true, render: (r) => r.period },
              {
                key: "users",
                header: "Users reviewed",
                render: (r) => r.totalUsers,
              },
              {
                key: "stale",
                header: "Stale permissions",
                render: (r) => (
                  <span className={r.stalePermissions > 0 ? "text-amber-400" : ""}>
                    {r.stalePermissions}
                  </span>
                ),
              },
              {
                key: "status",
                header: "Status",
                render: (r) => (
                  <Badge>
                    <FileCheck className="mr-1 inline h-3 w-3" />
                    {r.status}
                  </Badge>
                ),
              },
              {
                key: "date",
                header: "Generated",
                render: (r) => new Date(r.generatedAt).toLocaleDateString(),
              },
            ]}
            rows={accessReviews}
            rowKey={(r) => r.id}
            emptyMessage="No access reviews generated yet"
          />
        </TabsContent>
      </Tabs>

      <Dialog open={dsrOpen} onOpenChange={setDsrOpen}>
        <DialogContent className="max-h-[90dvh] overflow-y-auto sm:max-w-md">
          <DialogHeader>
            <DialogTitle>New data subject request</DialogTitle>
            <DialogDescription>
              Create a GDPR access, erasure, or portability request
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <label className="text-sm font-medium" htmlFor="dsr-email">
                Subject email
              </label>
              <Input
                id="dsr-email"
                type="email"
                className="mt-1 min-h-11"
                value={dsrEmail}
                onChange={(e) => setDsrEmail(e.target.value)}
                placeholder="subject@example.com"
              />
            </div>
            <div>
              <label className="text-sm font-medium" htmlFor="dsr-type">
                Request type
              </label>
              <select
                id="dsr-type"
                className="mt-1 w-full min-h-11 rounded-md border border-border bg-background px-3 text-sm"
                value={dsrType}
                onChange={(e) => setDsrType(e.target.value)}
              >
                <option value="access">Right to access (Art. 15)</option>
                <option value="erasure">Right to erasure (Art. 17)</option>
                <option value="portability">Data portability (Art. 20)</option>
              </select>
            </div>
            <PermissionButton
              minRole="admin"
              label="Submit data subject request"
              className="w-full min-h-11"
              onClick={handleNewDsr}
              disabled={busy || !dsrEmail}
            >
              Submit request
            </PermissionButton>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}

function ScoreCard({
  label,
  value,
  sub,
}: {
  label: string;
  value: string;
  sub?: string;
}) {
  return (
    <div className="rounded-lg border border-border bg-card p-4">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className="mt-1 text-2xl font-bold">{value}</p>
      {sub && <p className="mt-1 text-xs text-muted-foreground">{sub}</p>}
    </div>
  );
}
