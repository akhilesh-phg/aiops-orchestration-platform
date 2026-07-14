import { Cloud, Gauge, Graph, ShieldCheck, Users } from "@phosphor-icons/react/dist/ssr";

import { Card } from "@/components/ui/card";
import { ScrollReveal } from "@/components/ui/scroll-reveal";

const ITEMS = [
  {
    icon: Users,
    title: "Human-in-the-Loop",
    description: "Every autonomous action passes through configurable approval workflows.",
  },
  {
    icon: Cloud,
    title: "Deploy Anywhere",
    description: "Cloud, on-prem, hybrid, or air-gapped — your data stays in your environment.",
  },
  {
    icon: ShieldCheck,
    title: "Compliance First",
    description: "SOC 2, ISO 27001, HIPAA, GDPR, and SOX built into every layer.",
  },
  {
    icon: Graph,
    title: "Knowledge Graph",
    description: "Agents share context across your infrastructure topology and runbooks.",
  },
  {
    icon: Gauge,
    title: "Confidence Scoring",
    description: "Every recommendation includes a confidence score before execution.",
  },
];

export function Differentiators() {
  return (
    <section className="relative min-h-screen flex items-center justify-center section-py bg-background overflow-hidden" aria-labelledby="diff-heading">
      <div className="container-site relative z-10 pointer-events-none">
        <ScrollReveal>
          <h2 id="diff-heading" className="text-center font-heading text-3xl font-bold md:text-4xl text-foreground">
            Built for Enterprise Trust
          </h2>
          <p className="mx-auto mt-4 max-w-2xl text-center text-muted-foreground">
            Differentiators that set Purplehornbill apart from generic automation tools.
          </p>
        </ScrollReveal>

        <div className="mt-12 flex flex-wrap justify-center gap-6 pointer-events-auto">
          {ITEMS.map((item, i) => {
            const Icon = item.icon;
            return (
              <ScrollReveal key={item.title} delay={i * 0.05} className="flex w-full sm:w-[calc(50%-0.75rem)] lg:w-[calc(33.333%-1rem)]">
                <Card hover className="w-full h-full bg-secondary/30 border-border flex flex-col">
                  <Icon className="h-8 w-8 text-primary shrink-0" aria-hidden="true" weight="duotone" />
                  <h3 className="mt-4 font-heading text-xl font-semibold text-foreground">{item.title}</h3>
                  <p className="mt-2 text-muted-foreground flex-grow">{item.description}</p>
                </Card>
              </ScrollReveal>
            );
          })}
        </div>
      </div>
    </section>
  );
}
