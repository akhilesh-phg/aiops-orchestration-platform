import { AuditPageContent } from "@/components/audit/audit-page-content";

export default function AuditPage() {
  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Audit Log</h2>
        <p className="mt-1 text-muted-foreground">
          Immutable, hash-chained audit trail for all agent and user actions
        </p>
      </section>
      <AuditPageContent />
    </div>
  );
}
