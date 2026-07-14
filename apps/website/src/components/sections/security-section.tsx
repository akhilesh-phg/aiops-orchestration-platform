import { LockKey, ShieldCheck } from "@phosphor-icons/react/dist/ssr";

import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { StaticBackground } from "@/components/ui/static-background";

const COMPLIANCE = ["SOC 2", "ISO 27001", "HIPAA", "GDPR", "SOX", "PCI DSS"];

export function SecuritySection() {
  return (
    <section className="relative min-h-screen flex items-center justify-center section-py bg-hero-bg overflow-hidden" aria-labelledby="security-heading">
      <StaticBackground visibility="both" />
      <div className="container-site relative z-10 pointer-events-none">
        <div className="grid gap-12 lg:grid-cols-2 lg:items-center pointer-events-auto">
          <ScrollReveal>
            <h2 id="security-heading" className="font-heading text-3xl font-bold text-foreground md:text-4xl">
              Enterprise Security by Design
            </h2>
            <p className="mt-4 text-lg text-muted-foreground">
              Zero data leaves your environment with on-prem deployment. End-to-end encryption in
              transit and at rest, with immutable audit trails for every agent action.
            </p>
            <ul className="mt-8 space-y-4">
              {[
                "AES-256 encryption at rest",
                "TLS 1.3 in transit",
                "Application-level encryption for secrets",
                "Immutable audit trail",
              ].map((item) => (
                <li key={item} className="flex items-center gap-3 text-foreground/90">
                  <ShieldCheck className="h-5 w-5 shrink-0 text-primary" aria-hidden="true" weight="fill" />
                  {item}
                </li>
              ))}
            </ul>
          </ScrollReveal>

          <ScrollReveal delay={0.15}>
            <div className="rounded-xl border border-border bg-secondary/30 p-8">
              <LockKey className="h-12 w-12 text-primary" aria-hidden="true" weight="duotone" />
              <p className="mt-4 font-heading text-xl font-semibold text-foreground">
                Zero Trust Architecture
              </p>
              <p className="mt-2 text-muted-foreground">
                Role-based access, network segmentation, and continuous verification at every layer.
              </p>
              <div className="mt-8 grid grid-cols-2 gap-3 sm:grid-cols-3">
                {COMPLIANCE.map((cert) => (
                  <div
                    key={cert}
                    className="flex items-center justify-center rounded-md border border-border px-3 py-4 text-center text-sm font-semibold text-foreground bg-background/50"
                  >
                    {cert}
                  </div>
                ))}
              </div>
            </div>
          </ScrollReveal>
        </div>
      </div>
    </section>
  );
}
