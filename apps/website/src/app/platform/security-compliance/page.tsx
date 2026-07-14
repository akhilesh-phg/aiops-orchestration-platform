import { PageHeader } from "@/components/layout/page-header";
import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { createMetadata } from "@/lib/seo";

export const metadata = createMetadata({
  title: "Security & Compliance",
  description: "SOC 2, ISO 27001, HIPAA, GDPR compliance with zero-trust architecture and immutable audit trails.",
  path: "/platform/security-compliance/",
});

const FRAMEWORKS = [
  { name: "SOC 2 Type II", status: "In Progress" },
  { name: "ISO 27001", status: "Aligned" },
  { name: "HIPAA", status: "Aligned" },
  { name: "GDPR", status: "Compliant" },
  { name: "SOX", status: "Aligned" },
  { name: "PCI DSS", status: "Aligned" },
];

export default function SecurityCompliancePage() {
  return (
    <>
      <PageHeader
        badge="Platform"
        title="Security & Compliance"
        description="Compliance-first architecture with encryption at every layer, immutable audit trails, and zero-trust network design."
      />
      <section className="section-py">
        <div className="container-site space-y-16">
          <ScrollReveal>
            <h2 className="font-heading text-2xl font-bold">Encryption Architecture</h2>
            <div className="mt-8 grid gap-6 md:grid-cols-3">
              {[
                { title: "In Transit", desc: "TLS 1.3 for all API and agent communications" },
                { title: "At Rest", desc: "AES-256 encryption for all stored data and backups" },
                { title: "Application-Level", desc: "Field-level encryption for secrets and PII" },
              ].map((layer) => (
                <div key={layer.title} className="rounded-[var(--radius-lg)] border border-border bg-surface p-6 shadow-[var(--shadow-card)]">
                  <h3 className="font-heading text-lg font-semibold">{layer.title}</h3>
                  <p className="mt-2 text-text-secondary">{layer.desc}</p>
                </div>
              ))}
            </div>
          </ScrollReveal>

          <ScrollReveal>
            <h2 className="font-heading text-2xl font-bold">Compliance Framework Coverage</h2>
            <div className="mt-8 overflow-x-auto">
              <table className="w-full min-w-[500px] text-left text-sm">
                <thead>
                  <tr className="border-b border-border">
                    <th scope="col" className="p-4 font-semibold">Framework</th>
                    <th scope="col" className="p-4 font-semibold">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {FRAMEWORKS.map((fw) => (
                    <tr key={fw.name} className="border-b border-border">
                      <td className="p-4 font-medium">{fw.name}</td>
                      <td className="p-4 text-primary">{fw.status}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </ScrollReveal>
        </div>
      </section>
    </>
  );
}
