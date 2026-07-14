import {
  Heartbeat,
  CurrencyDollar,
  FileText,
  GitBranch,
  RocketLaunch,
  HardDrives,
  ShieldCheck,
  TestTube,
} from "@phosphor-icons/react/dist/ssr";

import { Card } from "@/components/ui/card";
import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { AGENTS } from "@/lib/constants";

const ICON_MAP: Record<string, React.ElementType> = {
  GitBranch,
  Server: HardDrives,
  Activity: Heartbeat,
  Shield: ShieldCheck,
  DollarSign: CurrencyDollar,
  FileText,
  TestTube,
  Rocket: RocketLaunch,
};

export function FeatureGrid() {
  return (
    <section className="relative min-h-screen flex items-center justify-center section-py bg-background overflow-hidden" aria-labelledby="agents-heading">
      <div className="container-site relative z-10 pointer-events-none">
        <ScrollReveal>
          <h2 id="agents-heading" className="text-center font-heading text-3xl font-bold md:text-4xl text-foreground">
            8 Specialized AI Agents
          </h2>
          <p className="mx-auto mt-4 max-w-2xl text-center text-muted-foreground">
            Each agent masters a domain of your DevOps lifecycle — from CI/CD to release
            orchestration.
          </p>
        </ScrollReveal>

        <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-4 pointer-events-auto">
          {AGENTS.map((agent, i) => {
            const Icon = ICON_MAP[agent.icon] ?? GitBranch;
            return (
              <ScrollReveal key={agent.id} delay={i * 0.05}>
                <Card hover className="h-full bg-secondary/30 border-border">
                  <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-md bg-primary/10">
                    <Icon className="h-6 w-6 text-primary" aria-hidden="true" weight="duotone" />
                  </div>
                  <h3 className="font-heading text-lg font-semibold text-foreground">{agent.name}</h3>
                  <p className="mt-2 text-sm text-muted-foreground">{agent.description}</p>
                </Card>
              </ScrollReveal>
            );
          })}
        </div>
      </div>
    </section>
  );
}
