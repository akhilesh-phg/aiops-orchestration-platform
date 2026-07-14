import { PageHeader } from "@/components/layout/page-header";
import { JsonLd } from "@/components/layout/json-ld";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { Card } from "@/components/ui/card";
import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { PRICING_TIERS } from "@/lib/constants";
import { createMetadata, faqJsonLd } from "@/lib/seo";

export const metadata = createMetadata({
  title: "Pricing",
  description: "Transparent pricing for teams of all sizes. Starter, Pro, and Enterprise plans.",
  path: "/pricing/",
});

const FAQS = [
  {
    question: "Can I start with Advisory mode only?",
    answer: "Yes. All plans support starting in Advisory mode and graduating to Supervised or Autonomous as your team gains confidence.",
  },
  {
    question: "Is on-prem deployment available?",
    answer: "On-prem and air-gapped deployment are available on the Enterprise plan with dedicated support.",
  },
  {
    question: "What connectors are included?",
    answer: "Starter includes 10 connectors. Pro and Enterprise include all 31+ native connectors plus custom connector development on Enterprise.",
  },
];

const COMPARISON = [
  { feature: "AI Agents", starter: "3", pro: "8", enterprise: "8 + custom" },
  { feature: "Connectors", starter: "10", pro: "31+", enterprise: "31+ + custom" },
  { feature: "Agent Modes", starter: "Advisory", pro: "Advisory + Supervised", enterprise: "All modes" },
  { feature: "Deployment", starter: "Cloud", pro: "Cloud + Hybrid", enterprise: "All options" },
  { feature: "Support", starter: "Community", pro: "Priority", enterprise: "Dedicated CSM" },
];

export default function PricingPage() {
  return (
    <>
      <JsonLd data={faqJsonLd(FAQS)} />
      <PageHeader
        badge="Pricing"
        title="Simple, Transparent Pricing"
        description="Start with a free trial. Scale as your automation maturity grows."
      />
      <section className="section-py">
        <div className="container-site">
          <div className="grid gap-8 lg:grid-cols-3">
            {PRICING_TIERS.map((tier, i) => (
              <ScrollReveal key={tier.id} delay={i * 0.08}>
                <Card
                  className={`flex h-full flex-col ${tier.highlighted ? "ring-2 ring-primary shadow-[var(--shadow-glow)]" : ""}`}
                >
                  {tier.highlighted && (
                    <span className="mb-4 inline-block w-fit rounded-[var(--radius-full)] bg-primary px-3 py-1 text-xs font-semibold text-text-inverse">
                      Most Popular
                    </span>
                  )}
                  <h2 className="font-heading text-2xl font-bold">{tier.name}</h2>
                  <p className="mt-2 text-3xl font-bold text-primary">
                    {tier.price}
                    <span className="text-base font-normal text-text-secondary">{tier.period}</span>
                  </p>
                  <p className="mt-4 text-text-secondary">{tier.description}</p>
                  <ul className="mt-6 flex-1 space-y-3">
                    {tier.features.map((f) => (
                      <li key={f} className="flex items-start gap-2 text-sm">
                        <span className="text-primary" aria-hidden="true">✓</span>
                        {f}
                      </li>
                    ))}
                  </ul>
                  <Button
                    variant={tier.highlighted ? "default" : "secondary"}
                    className="mt-8 w-full"
                    asChild
                  >
                    <Link href={tier.id === "enterprise" ? "/contact/" : "/demo/"}>
                      {tier.cta}
                    </Link>
                  </Button>
                </Card>
              </ScrollReveal>
            ))}
          </div>

          <ScrollReveal delay={0.2}>
            <h2 className="mt-20 text-center font-heading text-2xl font-bold">Feature Comparison</h2>
            <div className="mt-8 overflow-x-auto">
              <table className="w-full min-w-[600px] text-left text-sm">
                <thead>
                  <tr className="border-b border-border">
                    <th scope="col" className="p-4 font-semibold">Feature</th>
                    <th scope="col" className="p-4 font-semibold">Starter</th>
                    <th scope="col" className="p-4 font-semibold">Pro</th>
                    <th scope="col" className="p-4 font-semibold">Enterprise</th>
                  </tr>
                </thead>
                <tbody>
                  {COMPARISON.map((row) => (
                    <tr key={row.feature} className="border-b border-border">
                      <td className="p-4 font-medium">{row.feature}</td>
                      <td className="p-4 text-text-secondary">{row.starter}</td>
                      <td className="p-4 text-text-secondary">{row.pro}</td>
                      <td className="p-4 font-medium text-primary">{row.enterprise}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </ScrollReveal>

          <ScrollReveal delay={0.3}>
            <h2 className="mt-20 font-heading text-2xl font-bold">FAQ</h2>
            <dl className="mt-8 space-y-6">
              {FAQS.map((faq) => (
                <div key={faq.question}>
                  <dt className="font-semibold">{faq.question}</dt>
                  <dd className="mt-2 text-text-secondary">{faq.answer}</dd>
                </div>
              ))}
            </dl>
          </ScrollReveal>
        </div>
      </section>
    </>
  );
}
