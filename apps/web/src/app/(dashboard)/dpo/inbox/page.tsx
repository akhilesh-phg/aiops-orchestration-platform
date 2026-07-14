"use client";

import Link from "next/link";

export default function DpoInboxPage() {
  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">DPO inbox</h2>
        <p className="mt-1 text-muted-foreground">
          Data Protection Officer workflow (GDPR Art. 37–39). Sign-off required on DPIAs and FRIAs.
        </p>
      </section>

      <div className="rounded-lg border p-6 space-y-4">
        <p className="text-sm">
          DPO contact is configured in deployment settings and published on the{" "}
          <Link href="/privacy" className="text-primary hover:underline">
            privacy page
          </Link>
          .
        </p>
        <p className="text-sm text-muted-foreground">
          Cases requiring sign-off: <code>case_type</code> in <code>dpia</code>, <code>fria</code> with{" "}
          <code>dpo_signoff_required=true</code>.
        </p>
        <p className="text-sm text-muted-foreground">
          Approve via <code>POST /api/v1/dpo/cases/&#123;id&#125;/signoff?dpo_id=...</code>
        </p>
      </div>
    </div>
  );
}
