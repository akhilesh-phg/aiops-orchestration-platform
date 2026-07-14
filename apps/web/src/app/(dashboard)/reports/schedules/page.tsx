"use client";

import Link from "next/link";
import { useState } from "react";

import { Button, Card, CardContent, CardHeader, CardTitle, Input } from "@aiops/ui";

import { canScheduleReports } from "@/lib/rbac";
import { useSession } from "@/lib/session";

interface Schedule {
  id: string;
  reportType: string;
  cron: string;
  recipients: string;
}

export default function ReportSchedulesPage() {
  const { user } = useSession();
  const canSchedule = canScheduleReports(user?.role ?? "viewer");

  const [schedules, setSchedules] = useState<Schedule[]>([
    { id: "1", reportType: "agent-activity", cron: "0 8 * * 1", recipients: "ops@example.com" },
  ]);
  const [reportType, setReportType] = useState("agent-activity");
  const [cron, setCron] = useState("0 8 * * 1");
  const [recipients, setRecipients] = useState("");

  const addSchedule = () => {
    if (!recipients) return;
    setSchedules((prev) => [
      ...prev,
      { id: crypto.randomUUID(), reportType, cron, recipients },
    ]);
    setRecipients("");
  };

  if (!canSchedule) {
    return (
      <div className="space-y-6">
        <p className="text-sm text-muted-foreground">Report scheduling requires admin role</p>
        <Button variant="outline" asChild>
          <Link href="/reports">Back to reports</Link>
        </Button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <section>
        <Link href="/reports" className="text-sm text-primary hover:underline">
          ← Reports
        </Link>
        <h2 className="mt-2 text-2xl font-bold tracking-tight">Report schedules</h2>
        <p className="mt-1 text-muted-foreground">Automate recurring report delivery</p>
      </section>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">New schedule</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <select
            className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
            value={reportType}
            onChange={(e) => setReportType(e.target.value)}
          >
            <option value="agent-activity">Agent activity</option>
            <option value="confidence">Confidence</option>
            <option value="compliance">Compliance</option>
          </select>
          <Input
            placeholder="Cron expression (e.g. 0 8 * * 1)"
            value={cron}
            onChange={(e) => setCron(e.target.value)}
          />
          <Input
            placeholder="Recipients (email)"
            value={recipients}
            onChange={(e) => setRecipients(e.target.value)}
          />
          <Button onClick={addSchedule}>Add schedule</Button>
        </CardContent>
      </Card>

      <ul className="space-y-3">
        {schedules.map((s) => (
          <li key={s.id} className="rounded-xl border border-border bg-card p-4 text-sm">
            <p className="font-medium capitalize">{s.reportType.replace("-", " ")}</p>
            <p className="text-muted-foreground">Cron: {s.cron}</p>
            <p className="text-muted-foreground">To: {s.recipients}</p>
          </li>
        ))}
      </ul>
    </div>
  );
}
