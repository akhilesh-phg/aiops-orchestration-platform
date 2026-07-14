import { ApprovalsPanel } from "@/components/approvals/approvals-panel";

export default function ApprovalsPage() {
  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Approval Queue</h2>
        <p className="mt-1 text-muted-foreground">
          Human-in-the-loop review for agent actions requiring approval
        </p>
      </section>
      <ApprovalsPanel />
    </div>
  );
}
