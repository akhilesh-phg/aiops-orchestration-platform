import { PageHeader } from "@/components/layout/page-header";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { createMetadata } from "@/lib/seo";

export const metadata = createMetadata({
  title: "DevOps Teams",
  description: "AI that learns your infrastructure, respects your processes, and never goes rogue.",
  path: "/solutions/devops-teams/",
});

export default function DevOpsTeamsPage() {
  return (
    <>
      <PageHeader
        badge="Solutions"
        title="For DevOps Teams"
        description="Automate the toil without losing control. Human-in-the-loop approvals and confidence scoring on every action."
      />
      <section className="section-py">
        <div className="container-site max-w-3xl">
          <ScrollReveal>
            <ul className="space-y-4 text-lg text-text-secondary">
              <li>• Start in Advisory mode, graduate to Supervised and Autonomous</li>
              <li>• 31+ connectors plug into your existing toolchain</li>
              <li>• Confidence scores help you trust (or reject) agent recommendations</li>
              <li>• Full audit trail for every automated action</li>
            </ul>
            <Button className="mt-8" size="lg" asChild><Link href="/demo/">
              Book a Demo
            </Link></Button>
          </ScrollReveal>
        </div>
      </section>
    </>
  );
}
