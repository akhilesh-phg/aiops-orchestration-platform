import { PageHeader } from "@/components/layout/page-header";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { createMetadata } from "@/lib/seo";

export const metadata = createMetadata({
  title: "Security Leaders",
  description: "Compliance-first automation with SOC 2, ISO 27001, HIPAA, and GDPR built into every layer.",
  path: "/solutions/security-leaders/",
});

export default function SecurityLeadersPage() {
  return (
    <>
      <PageHeader
        badge="Solutions"
        title="For Security Leaders"
        description="Compliance-first from Day 1. Immutable audit trails, zero-trust architecture, and data sovereignty with on-prem deployment."
      />
      <section className="section-py">
        <div className="container-site max-w-3xl">
          <ScrollReveal>
            <ul className="space-y-4 text-lg text-text-secondary">
              <li>• SOC 2, ISO 27001, HIPAA, GDPR, and SOX alignment</li>
              <li>• Zero data egress with on-prem and air-gapped options</li>
              <li>• Immutable audit trail for every agent action</li>
              <li>• PII detection and data classification built-in</li>
            </ul>
            <Button className="mt-8" size="lg" asChild><Link href="/platform/security-compliance/">
              View Security Details
            </Link></Button>
          </ScrollReveal>
        </div>
      </section>
    </>
  );
}
