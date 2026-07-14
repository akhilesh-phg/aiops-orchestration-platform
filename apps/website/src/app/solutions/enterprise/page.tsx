import { PageHeader } from "@/components/layout/page-header";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { createMetadata } from "@/lib/seo";

export const metadata = createMetadata({
  title: "Enterprise",
  description: "Scale DevOps automation across global teams with enterprise-grade security and SLAs.",
  path: "/solutions/enterprise/",
});

export default function EnterprisePage() {
  return (
    <>
      <PageHeader
        badge="Solutions"
        title="Enterprise"
        description="Reduce DevOps headcount costs by 60% while increasing deployment velocity across global teams."
      />
      <section className="section-py">
        <div className="container-site max-w-3xl">
          <ScrollReveal>
            <ul className="space-y-4 text-lg text-text-secondary">
              <li>• Dedicated customer success manager and custom SLAs</li>
              <li>• On-prem and air-gapped deployment options</li>
              <li>• SSO/SAML, RBAC, and custom connector development</li>
              <li>• Autonomous agent mode with full audit compliance</li>
            </ul>
            <Button className="mt-8" size="lg" asChild><Link href="/demo/">
              Talk to Sales
            </Link></Button>
          </ScrollReveal>
        </div>
      </section>
    </>
  );
}
