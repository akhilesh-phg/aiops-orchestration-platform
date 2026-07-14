import { PageHeader } from "@/components/layout/page-header";
import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { createMetadata } from "@/lib/seo";

export const metadata = createMetadata({
  title: "Company",
  description: "About Purplehornbill — building autonomous AIOps for modern infrastructure teams.",
  path: "/company/",
});

const VALUES = [
  {
    title: "Innovation",
    description:
      "We don't patch old workflows with new tooling. We rebuild the category from first principles.",
  },
  {
    title: "Reliability",
    description:
      "When systems break at 3am, there is no room for maybe. Our platform acts with precision, every time.",
  },
  {
    title: "Trust",
    description:
      "Autonomy is the destination. Human-in-the-loop is the on-ramp. Every action is explainable, auditable, and yours to control.",
  },
] as const;

export default function CompanyPage() {
  return (
    <>
      <PageHeader
        badge="About us"
        title="Modern software doesn't sleep. Neither should your operations."
        description="Purplehornbill was founded on a single belief: operational knowledge shouldn't live in a handful of people's heads. It should be encoded, automated, and continuously improving, so every engineering team, whether five people or five hundred, can operate with the capacity of a world-class infrastructure org."
      />
      <section className="section-py">
        <div className="container-site max-w-4xl space-y-16">
          <ScrollReveal>
            <p className="text-lg leading-relaxed text-muted-foreground">
              We build autonomous AIOps agents that detect anomalies, trace root causes, and remediate
              incidents end-to-end across CI/CD pipelines, cloud infrastructure, security posture, and cost.
              No more alert fatigue. No more war-room scrambles. Just outcomes. And because trust is earned
              incrementally, every agent ships with human-in-the-loop controls, confidence scoring, and full
              auditability, so your team stays in command as autonomy scales.
            </p>
          </ScrollReveal>

          <ScrollReveal delay={0.1}>
            <div className="border-t border-border pt-12">
              <h2 className="font-heading text-2xl font-bold text-foreground">Our Mission</h2>
              <p className="mt-4 text-xl font-medium leading-normal text-foreground/90">
                Eliminate operational toil while maintaining the trust, compliance, and control that enterprise
                infrastructure demands.
              </p>
            </div>
          </ScrollReveal>

          <ScrollReveal delay={0.2}>
            <div className="grid gap-6 sm:grid-cols-3">
              {VALUES.map((value) => (
                <div key={value.title} className="rounded-lg border border-border bg-card p-6">
                  <h3 className="text-sm font-semibold uppercase tracking-wider text-primary">
                    {value.title}
                  </h3>
                  <p className="mt-3 text-base leading-relaxed text-muted-foreground">
                    {value.description}
                  </p>
                </div>
              ))}
            </div>
          </ScrollReveal>
        </div>
      </section>
    </>
  );
}
