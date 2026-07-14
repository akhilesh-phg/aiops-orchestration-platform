import { ConnectorWizard } from "@/components/connectors/connector-wizard";

export default function NewConnectorPage() {
  return (
    <div className="space-y-6">
      <section>
        <h2 className="text-2xl font-bold tracking-tight">Add connector</h2>
        <p className="mt-1 text-muted-foreground">Configure a new integration</p>
      </section>
      <ConnectorWizard />
    </div>
  );
}
