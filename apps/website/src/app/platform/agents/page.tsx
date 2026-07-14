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

import { PageHeader } from "@/components/layout/page-header";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { AGENTS } from "@/lib/constants";
import { createMetadata } from "@/lib/seo";

export const metadata = createMetadata({
  title: "AI Agents",
  description: "Eight specialized AI agents for CI/CD, infrastructure, security, monitoring, and more.",
  path: "/platform/agents/",
});

const ICON_MAP: Record<string, React.ElementType> = {
  GitBranch, Server: HardDrives, Activity: Heartbeat, Shield: ShieldCheck, DollarSign: CurrencyDollar, FileText, TestTube, Rocket: RocketLaunch,
};

const MODES = [
  { name: "Advisory", desc: "Agents recommend actions; humans execute." },
  { name: "Supervised", desc: "Agents propose actions; humans approve before execution." },
  { name: "Autonomous", desc: "Agents execute within policy guardrails with audit trails." },
];

export default function AgentsPage() {
  return (
    <>
      <PageHeader
        badge="Platform"
        title="8 Specialized AI Agents"
        description="Each agent masters a domain of your DevOps lifecycle with configurable operating modes."
      />
      <section className="section-py">
        <div className="container-site space-y-16">
          <div className="grid gap-8 lg:grid-cols-2">
            {AGENTS.map((agent, i) => {
              const Icon = ICON_MAP[agent.icon] ?? GitBranch;
              return (
                <ScrollReveal key={agent.id} delay={i * 0.03}>
                  <Card className="h-full">
                    <div className="flex items-start gap-4">
                      <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-[var(--radius-md)] bg-primary/10">
                        <Icon className="h-6 w-6 text-primary" aria-hidden="true" weight="duotone" />
                      </div>
                      <div>
                        <h2 className="font-heading text-xl font-semibold">{agent.name}</h2>
                        <p className="mt-2 text-text-secondary">{agent.description}</p>
                        <ul className="mt-4 space-y-1 text-sm text-text-secondary">
                          <li>• Multi-mode operation (Advisory → Autonomous)</li>
                          <li>• Confidence scoring on every action</li>
                          <li>• Full audit trail integration</li>
                        </ul>
                      </div>
                    </div>
                  </Card>
                </ScrollReveal>
              );
            })}
          </div>

          <ScrollReveal>
            <h2 className="font-heading text-2xl font-bold">Operating Modes</h2>
            <div className="mt-8 grid gap-6 md:grid-cols-3">
              {MODES.map((mode, i) => (
                <Card key={mode.name}>
                  <Badge variant="accent" className="mb-3">
                    Step {i + 1}
                  </Badge>
                  <h3 className="font-heading text-lg font-semibold">{mode.name}</h3>
                  <p className="mt-2 text-text-secondary">{mode.desc}</p>
                </Card>
              ))}
            </div>
          </ScrollReveal>
        </div>
      </section>
    </>
  );
}
