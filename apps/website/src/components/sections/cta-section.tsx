"use client";

import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { StaticBackground } from "@/components/ui/static-background";

export function CtaSection() {
  return (
    <section
      className="relative min-h-screen flex items-center justify-center section-py overflow-hidden bg-hero-bg"
      aria-labelledby="cta-heading"
    >
      <StaticBackground visibility="both" />
      <div
        className="absolute inset-0 z-[2] bg-gradient-to-br from-primary/20 via-background to-background pointer-events-none"
        aria-hidden="true"
      />
      <div className="container-site relative z-10 pointer-events-none">
        <ScrollReveal>
          <div className="mx-auto max-w-2xl text-center pointer-events-auto">
            <h2 id="cta-heading" className="font-heading text-3xl font-bold text-foreground md:text-4xl">
              Ready to Automate Your DevOps?
            </h2>
            <p className="mt-4 text-lg text-muted-foreground">
              Book a personalized demo and see how AI agents can transform your infrastructure
              operations.
            </p>
            <div className="mt-8 flex flex-wrap justify-center gap-4">
              <Button
                variant="default"
                size="lg"
                asChild
              >
                <Link href="/demo">Book a Demo</Link>
              </Button>
              <Button
                variant="outline"
                size="lg"
                asChild
              >
                <Link href="/contact">Contact Sales</Link>
              </Button>
            </div>
          </div>
        </ScrollReveal>
      </div>
    </section>
  );
}
