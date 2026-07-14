"use client";

export default function TrainingPage() {
  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Compliance training</h2>
        <p className="mt-1 text-muted-foreground">
          Security awareness, GDPR, HIPAA, AML, and anti-bribery modules with recertification tracking.
        </p>
      </section>
      <p className="text-sm text-muted-foreground">
        Check status: <code>GET /api/v1/training/users/&#123;id&#125;/status</code>
      </p>
    </div>
  );
}
