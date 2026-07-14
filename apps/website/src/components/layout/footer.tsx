import Link from "next/link";

import { SITE } from "@/lib/constants";

const FOOTER_LINKS = {
  Platform: [
    { label: "Overview", href: "/platform/" },
    { label: "AI Agents", href: "/platform/agents/" },
    { label: "Connectors", href: "/platform/connectors/" },
    { label: "Security & Compliance", href: "/platform/security-compliance/" },
    { label: "Deployment Options", href: "/platform/deployment/" },
  ],
  Solutions: [
    { label: "Enterprise", href: "/solutions/enterprise/" },
    { label: "DevOps Teams", href: "/solutions/devops-teams/" },
    { label: "Security Leaders", href: "/solutions/security-leaders/" },
  ],
  Resources: [
    { label: "Blog", href: "/resources/blog/" },
    { label: "Case Studies", href: "/resources/case-studies/" },
  ],
  Company: [
    { label: "About Us", href: "/company/" },
    { label: "Contact", href: "/contact/" },
    { label: "Careers", href: "#" },
    { label: "Trust Center", href: "#" },
  ],
};

export function Footer() {
  return (
    <footer className="bg-hero-bg border-t border-border section-py" role="contentinfo">
      <div className="container-site">
        <div className="grid gap-12 md:grid-cols-2 lg:grid-cols-6">
          <div className="lg:col-span-2">
            <p className="font-heading text-2xl font-bold text-foreground">{SITE.name}</p>
            <p className="mt-4 max-w-sm text-sm text-muted-foreground">{SITE.description}</p>
            <p className="mt-6 inline-flex items-center gap-2 rounded-md border border-border px-3 py-1.5 text-xs font-semibold text-foreground">
              SOC 2 Type II (In Progress)
            </p>
          </div>

          {Object.entries(FOOTER_LINKS).map(([title, links]) => (
            <div key={title}>
              <h3 className="mb-4 text-sm font-semibold uppercase tracking-wider text-muted-foreground">
                {title}
              </h3>
              <ul className="flex flex-col gap-2">
                {links.map((link) => (
                  <li key={link.label}>
                    <Link
                      href={link.href}
                      className="text-sm text-foreground/80 transition-colors hover:text-foreground"
                    >
                      {link.label}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        <div className="mt-12 flex flex-col items-center justify-between gap-4 border-t border-border pt-8 sm:flex-row">
          <p className="text-sm text-muted-foreground">
            © {new Date().getFullYear()} {SITE.name}. All rights reserved.
          </p>
          <div className="flex gap-6 text-sm text-muted-foreground">
            <Link href="/privacy/" className="hover:text-foreground">
              Privacy
            </Link>
            <Link href="/terms/" className="hover:text-foreground">
              Terms
            </Link>
          </div>
        </div>
      </div>
    </footer>
  );
}
