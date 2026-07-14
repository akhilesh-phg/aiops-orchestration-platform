import { Cloud, HardDrives as HardDrive, Stack as Layers, LockKey } from "@phosphor-icons/react/dist/ssr";

import { PageHeader } from "@/components/layout/page-header";
import { Card } from "@/components/ui/card";
import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { createMetadata } from "@/lib/seo";

export const metadata = createMetadata({
  title: "Deployment",
  description: "Deploy Purplehornbill in the cloud, on-premises, hybrid, or fully air-gapped environments.",
  path: "/platform/deployment/",
});

const MODES = [
  { icon: Cloud, title: "Cloud", desc: "Fully managed SaaS on AWS, Azure, or GCP with automatic updates." },
  { icon: HardDrive, title: "On-Premises", desc: "Install in your data center with zero data egress." },
  { icon: Layers, title: "Hybrid", desc: "Control plane in cloud, agents on-prem for sensitive workloads." },
  { icon: LockKey, title: "Air-Gapped", desc: "Fully isolated deployment for regulated industries." },
];

export default function DeploymentPage() {
  return (
    <>
      <PageHeader
        badge="Platform"
        title="Deploy Anywhere"
        description="Your infrastructure, your rules. Choose the deployment model that fits your security and compliance requirements."
      />
      <section className="section-py">
        <div className="container-site">
          <div className="grid gap-8 md:grid-cols-2">
            {MODES.map((mode, i) => {
              const Icon = mode.icon;
              return (
                <ScrollReveal key={mode.title} delay={i * 0.05}>
                  <Card hover className="h-full">
                    <Icon className="h-10 w-10 text-primary" aria-hidden="true" weight="duotone" />
                    <h2 className="mt-4 font-heading text-xl font-semibold">{mode.title}</h2>
                    <p className="mt-2 text-text-secondary">{mode.desc}</p>
                  </Card>
                </ScrollReveal>
              );
            })}
          </div>
        </div>
      </section>
    </>
  );
}
