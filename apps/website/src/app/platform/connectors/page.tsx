import { PageHeader } from "@/components/layout/page-header";
import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { CONNECTORS } from "@/lib/constants";
import { createMetadata } from "@/lib/seo";

export const metadata = createMetadata({
  title: "Connectors",
  description: "31+ native integrations with AWS, Azure, GCP, Kubernetes, Jenkins, Datadog, and more.",
  path: "/platform/connectors/",
});

const ALL_CONNECTORS = [
  ...CONNECTORS,
  "GitHub", "GitLab", "Prometheus", "Splunk", "ServiceNow", "Confluence",
  "Helm", "Docker", "Ansible", "CircleCI", "SonarQube", "Snyk",
  "HashiCorp Vault", "Consul", "Elasticsearch", "New Relic",
  "CloudWatch", "Azure DevOps", "OpenShift", "Nomad",
];

export default function ConnectorsPage() {
  return (
    <>
      <PageHeader
        badge="Platform"
        title="31+ Native Connectors"
        description="Plug into your existing toolchain without rip-and-replace. Every connector supports bidirectional sync and real-time webhooks."
      />
      <section className="section-py">
        <div className="container-site">
          <ScrollReveal>
            <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
              {ALL_CONNECTORS.map((name) => (
                <div
                  key={name}
                  className="flex items-center justify-center rounded-[var(--radius-md)] border border-border bg-surface px-4 py-6 text-center text-sm font-semibold shadow-[var(--shadow-card)] transition-shadow hover:shadow-[var(--shadow-elevated)]"
                >
                  {name}
                </div>
              ))}
            </div>
          </ScrollReveal>
        </div>
      </section>
    </>
  );
}
