"use client";

export default function AuditsPage() {
  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Internal audits</h2>
        <p className="mt-1 text-muted-foreground">
          Audit schedule, findings register, and corrective action plans (ISO 27001 A.9.2).
        </p>
      </section>
      <p className="text-sm text-muted-foreground">
        Findings auto-create risk register entries. Overdue CAPs surface on the compliance dashboard.
      </p>
    </div>
  );
}
