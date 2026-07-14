import Link from "next/link";

import { PageHeader } from "@/components/layout/page-header";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { createMetadata } from "@/lib/seo";

export const metadata = createMetadata({
  title: "Case Studies",
  description: "See how engineering teams use Purplehornbill to automate DevOps at scale.",
  path: "/resources/case-studies/",
});

const STUDIES = [
  {
    title: "Enterprise SaaS: 70% Faster Incident Resolution",
    industry: "SaaS",
    summary: "A 500-person engineering org reduced MTTR from 4 hours to 72 minutes using the Monitoring & Incident Agent.",
  },
  {
    title: "FinTech: Compliance Automation at Scale",
    industry: "Financial Services",
    summary: "Automated SOC 2 evidence collection and audit trail generation across 200+ microservices.",
  },
  {
    title: "Healthcare: Air-Gapped Deployment Success",
    industry: "Healthcare",
    summary: "Deployed on-prem with HIPAA alignment and zero data egress for patient data environments.",
  },
];

export default function CaseStudiesPage() {
  return (
    <>
      <PageHeader
        badge="Resources"
        title="Case Studies"
        description="Real-world results from teams using Purplehornbill to transform their DevOps operations."
      />
      <section className="section-py">
        <div className="container-site grid gap-8 md:grid-cols-3">
          {STUDIES.map((study, i) => (
            <ScrollReveal key={study.title} delay={i * 0.08}>
              <Card hover className="h-full">
                <span className="text-xs font-semibold uppercase tracking-wider text-primary">{study.industry}</span>
                <h2 className="mt-2 font-heading text-lg font-semibold">{study.title}</h2>
                <p className="mt-4 text-text-secondary">{study.summary}</p>
              </Card>
            </ScrollReveal>
          ))}
        </div>

        <ScrollReveal delay={0.25} className="mt-16 flex justify-center">
          <Button variant="default" size="lg" asChild>
            <Link href="/contact/">Get In Touch</Link>
          </Button>
        </ScrollReveal>
      </section>
    </>
  );
}
