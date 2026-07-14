import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { SOCIAL_PROOF } from "@/lib/constants";

export function SocialProof() {
  return (
    <section className="min-h-screen flex items-center justify-center border-y border-border bg-background py-12" aria-label="Trusted by">
      <div className="container-site">
        <ScrollReveal>
          <p className="mb-8 text-center text-sm font-medium uppercase tracking-wider text-muted-foreground">
            Trusted by engineering teams at
          </p>
          <ul className="flex flex-wrap items-center justify-center gap-8 md:gap-12">
            {SOCIAL_PROOF.map((name) => (
              <li key={name}>
                <span className="font-heading text-lg font-semibold text-muted-foreground grayscale transition-all duration-[var(--transition-base)] hover:grayscale-0 hover:text-primary md:text-xl">
                  {name}
                </span>
              </li>
            ))}
          </ul>
        </ScrollReveal>
      </div>
    </section>
  );
}
