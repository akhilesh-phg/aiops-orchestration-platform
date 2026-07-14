import { AnimatedCounter } from "@/components/ui/animated-counter";
import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { METRICS } from "@/lib/constants";

export function Metrics() {
  return (
    <section className="relative min-h-screen flex items-center justify-center section-py bg-background overflow-hidden" aria-labelledby="metrics-heading">
      <div className="container-site relative z-10 pointer-events-none">
        <ScrollReveal>
          <h2 id="metrics-heading" className="text-center font-heading text-3xl font-bold md:text-4xl text-foreground">
            Platform at a Glance
          </h2>
        </ScrollReveal>

        <div className="mt-12 grid gap-8 sm:grid-cols-2 lg:grid-cols-4 pointer-events-auto">
          {METRICS.map((metric, i) => (
            <ScrollReveal key={metric.label} delay={i * 0.08}>
              <AnimatedCounter
                value={metric.value}
                suffix={metric.suffix}
                label={metric.label}
              />
            </ScrollReveal>
          ))}
        </div>

        <ScrollReveal delay={0.2} className="pointer-events-auto">
          <blockquote className="mx-auto mt-16 max-w-2xl text-center">
            <p className="text-lg italic text-muted-foreground">
              &ldquo;Purplehornbill reduced our mean time to resolution by 70% while keeping our
              security team in full control of every automated action.&rdquo;
            </p>
            <footer className="mt-4 text-sm font-semibold text-foreground">
              — VP Engineering, Enterprise SaaS
            </footer>
          </blockquote>
        </ScrollReveal>
      </div>
    </section>
  );
}
