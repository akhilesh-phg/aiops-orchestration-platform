import { Link, Gear, Lightning } from "@phosphor-icons/react/dist/ssr";

import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { CONNECTORS } from "@/lib/constants";
import { StaticBackground } from "@/components/ui/static-background";

const STEPS = [
  {
    icon: Link,
    title: "Connect",
    description: "Plug in your existing toolchain with 31+ native connectors.",
  },
  {
    icon: Gear,
    title: "Configure",
    description: "Set agent modes: Advisory → Supervised → Autonomous with approval gates.",
  },
  {
    icon: Lightning,
    title: "Automate",
    description: "Let AI agents resolve incidents, optimize pipelines, and ship faster.",
  },
];

export function HowItWorks() {
  return (
    <section className="relative min-h-screen flex items-center justify-center section-py bg-hero-bg overflow-hidden" aria-labelledby="how-heading">
      <StaticBackground visibility="both" />
      <div className="container-site relative z-10 pointer-events-none">
        <ScrollReveal>
          <h2 id="how-heading" className="text-center font-heading text-3xl font-bold md:text-4xl text-foreground">
            How It Works
          </h2>
          <p className="mx-auto mt-4 max-w-2xl text-center text-muted-foreground">
            Three steps from integration to autonomous operations.
          </p>
        </ScrollReveal>

        <div className="relative mt-16 grid gap-12 md:grid-cols-3 pointer-events-auto">
          <div
            className="absolute top-16 hidden h-0.5 w-2/3 left-[16.66%] bg-gradient-to-r from-primary/20 via-primary to-primary/20 md:block"
            aria-hidden="true"
          />

          {STEPS.map((step, i) => {
            const Icon = step.icon;
            return (
              <ScrollReveal key={step.title} delay={i * 0.1}>
                <div className="relative flex flex-col items-center text-center">
                  <div className="flex h-16 w-16 items-center justify-center rounded-full bg-primary text-primary-foreground shadow-lg">
                    <Icon className="h-8 w-8" aria-hidden="true" weight="fill" />
                  </div>
                  <h3 className="mt-6 font-heading text-xl font-semibold text-foreground">{step.title}</h3>
                  <p className="mt-2 max-w-xs text-muted-foreground">{step.description}</p>
                  {i === 0 && (
                    <div className="mt-6 flex flex-wrap justify-center gap-2">
                      {CONNECTORS.slice(0, 8).map((c) => (
                        <span
                          key={c}
                          className="rounded-full bg-secondary px-3 py-1 text-xs font-medium text-secondary-foreground border border-border"
                        >
                          {c}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </ScrollReveal>
            );
          })}
        </div>
      </div>
    </section>
  );
}
