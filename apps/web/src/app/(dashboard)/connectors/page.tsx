import { ConnectorsList } from "@/components/connectors/connectors-list";

export default function ConnectorsPage() {
  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Connectors</h2>
        <p className="mt-1 text-muted-foreground">
          Integrate external systems for agent actions and observability
        </p>
      </section>
      <ConnectorsList />
    </div>
  );
}
