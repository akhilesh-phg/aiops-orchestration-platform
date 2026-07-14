import { ScrollReveal } from "@/components/ui/scroll-reveal";

type PageHeaderProps = {
  title: string;
  description: string;
  badge?: string;
};

export function PageHeader({ title, description, badge }: PageHeaderProps) {
  return (
    <section className="bg-dark-section pb-16 pt-32">
      <div className="container-site">
        <ScrollReveal>
          {badge && (
            <p className="mb-4 text-sm font-semibold uppercase tracking-wider text-accent">{badge}</p>
          )}
          <h1 className="max-w-3xl font-heading text-4xl font-bold text-text-inverse md:text-5xl lg:text-6xl">
            {title}
          </h1>
          <p className="mt-6 max-w-2xl text-lg text-[hsl(var(--color-steel))]">{description}</p>
        </ScrollReveal>
      </div>
    </section>
  );
}
