import { PageHeader } from "@/components/layout/page-header";
import { Card } from "@/components/ui/card";
import { ScrollReveal } from "@/components/ui/scroll-reveal";
import { createMetadata } from "@/lib/seo";

export const metadata = createMetadata({
  title: "Blog",
  description: "Insights on AIOps, DevOps automation, and enterprise AI agents.",
  path: "/resources/blog/",
});

const POSTS = [
  { title: "Introducing Purplehornbill: AI Agents for DevOps", date: "May 2026", excerpt: "Why we built an AIOps platform with human-in-the-loop at its core." },
  { title: "Advisory vs Supervised vs Autonomous: Choosing Your Agent Mode", date: "May 2026", excerpt: "A framework for gradually increasing automation trust." },
  { title: "Building a Knowledge Graph for Infrastructure", date: "Apr 2026", excerpt: "How shared context makes AI agents dramatically more effective." },
];

export default function BlogPage() {
  return (
    <>
      <PageHeader
        badge="Resources"
        title="Blog"
        description="Insights, product updates, and best practices for AI-powered DevOps."
      />
      <section className="section-py">
        <div className="container-site space-y-8">
          {POSTS.map((post, i) => (
            <ScrollReveal key={post.title} delay={i * 0.05}>
              <Card hover>
                <time className="text-sm text-text-secondary" dateTime="2026-05-01">{post.date}</time>
                <h2 className="mt-2 font-heading text-xl font-semibold">{post.title}</h2>
                <p className="mt-2 text-text-secondary">{post.excerpt}</p>
              </Card>
            </ScrollReveal>
          ))}
        </div>
      </section>
    </>
  );
}
