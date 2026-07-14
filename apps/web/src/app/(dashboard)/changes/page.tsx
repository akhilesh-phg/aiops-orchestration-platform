"use client";

export default function ChangesPage() {
  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Change management</h2>
        <p className="mt-1 text-muted-foreground">
          Formal change tickets with CAB approval for production high-risk changes (SOX, SOC 2 CC8.1, ISO 27001 A.8.32).
        </p>
      </section>
      <p className="text-sm text-muted-foreground">
        Create changes via <code>POST /api/v1/changes</code>. Production + high/critical risk requires two approvers.
      </p>
    </div>
  );
}
