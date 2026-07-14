import Link from "next/link";
import { ArrowRight } from "@phosphor-icons/react/dist/ssr";

import { PageHeader } from "@/components/layout/page-header";
import { Card } from "@/components/ui/card";
import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { createMetadata } from "@/lib/seo";

export const metadata = createMetadata({
  title: "Platform",
  description: "Production-grade AIOps architecture with LangGraph agents, knowledge graph, and deploy-anywhere flexibility.",
  path: "/platform/",
});

const SUB_PAGES = [
  { href: "/platform/agents/", title: "AI Agents", desc: "8 specialized agents for every DevOps domain" },
  { href: "/platform/connectors/", title: "Connectors", desc: "31+ native integrations with your toolchain" },
  { href: "/platform/security-compliance/", title: "Security & Compliance", desc: "Enterprise-grade security from day one" },
  { href: "/platform/deployment/", title: "Deployment", desc: "Cloud, on-prem, hybrid, and air-gapped" },
];

export default function PlatformPage() {
  return (
    <>
      <PageHeader
        badge="Platform"
        title="The AIOps Orchestration Platform"
        description="LangGraph-powered agents, a shared knowledge graph, and human-in-the-loop controls — built for production infrastructure at scale."
      />
      <section className="section-py">
        <div className="container-site">
          <ScrollReveal>
            <h2 className="font-heading text-2xl font-bold">Architecture Overview</h2>
            <p className="mt-4 max-w-3xl text-text-secondary">
              Purplehornbill connects to your existing toolchain, builds a knowledge graph of your infrastructure
              topology, and deploys specialized AI agents that operate in Advisory, Supervised, or Autonomous modes.
            </p>
          </ScrollReveal>

          <div className="mt-12 grid gap-6 md:grid-cols-2">
            {SUB_PAGES.map((page, i) => (
              <ScrollReveal key={page.href} delay={i * 0.05}>
                <Link href={page.href} className="group block h-full">
                  <Card hover className="h-full">
                    <h3 className="font-heading text-xl font-semibold group-hover:text-primary">{page.title}</h3>
                    <p className="mt-2 text-text-secondary">{page.desc}</p>
                    <span className="mt-4 inline-flex items-center gap-1 text-sm font-semibold text-primary">
                      Learn more <ArrowRight className="h-4 w-4" aria-hidden="true" weight="bold" />
                    </span>
                  </Card>
                </Link>
              </ScrollReveal>
            ))}
          </div>

          <ScrollReveal delay={0.2}>
            <div className="mt-16 overflow-x-auto rounded-[var(--radius-lg)] border border-border">
              <table className="w-full min-w-[600px] text-left text-sm">
                <caption className="sr-only">Comparison of manual DevOps vs Purplehornbill</caption>
                <thead>
                  <tr className="border-b border-border bg-[hsl(var(--color-deep-indigo)/0.04)]">
                    <th scope="col" className="p-4 font-semibold">Capability</th>
                    <th scope="col" className="p-4 font-semibold">Manual DevOps</th>
                    <th scope="col" className="p-4 font-semibold text-primary">Purplehornbill</th>
                  </tr>
                </thead>
                <tbody>
                  {[
                    ["Incident MTTR", "Hours", "Minutes"],
                    ["Pipeline optimization", "Manual tuning", "AI-driven"],
                    ["Compliance evidence", "Manual collection", "Auto-generated"],
                    ["Deployment modes", "Single cloud", "Cloud + on-prem + hybrid"],
                  ].map(([cap, manual, ai]) => (
                    <tr key={cap} className="border-b border-border">
                      <td className="p-4 font-medium">{cap}</td>
                      <td className="p-4 text-text-secondary">{manual}</td>
                      <td className="p-4 font-medium text-primary">{ai}</td>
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
