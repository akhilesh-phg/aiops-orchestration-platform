import { ReportsPanel } from "@/components/reports/reports-panel";

export default function ReportsPage() {
  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Reports</h2>
        <p className="mt-1 text-muted-foreground">
          Generate and schedule operational and compliance reports
        </p>
      </section>
      <ReportsPanel />
    </div>
  );
}
