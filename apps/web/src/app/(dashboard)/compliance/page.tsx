import { ComplianceDashboardPanel } from "@/components/compliance/compliance-dashboard";

export default function CompliancePage() {
  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Compliance</h2>
        <p className="mt-1 text-muted-foreground">
          Framework scores, evidence collection, GDPR data subject requests, and access reviews
        </p>
      </section>
      <ComplianceDashboardPanel />
    </div>
  );
}
