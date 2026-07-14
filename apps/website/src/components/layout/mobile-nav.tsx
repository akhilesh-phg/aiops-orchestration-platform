"use client";

import { AnimatePresence, motion } from "framer-motion";
import Link from "next/link";

import { Button } from "@/components/ui/button";
import { NAV, SITE } from "@/lib/constants";
import { useReducedMotion } from "@/lib/use-reduced-motion";

type MobileNavProps = {
  open: boolean;
  onClose: () => void;
};

export function MobileNav({ open, onClose }: MobileNavProps) {
  const reducedMotion = useReducedMotion();

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          id="mobile-navigation"
          className="fixed inset-0 z-[var(--z-overlay)] flex flex-col bg-background/95 backdrop-blur-md md:hidden"
          initial={reducedMotion ? false : { opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={reducedMotion ? undefined : { opacity: 0 }}
          role="dialog"
          aria-modal="true"
          aria-label="Mobile navigation"
        >
          <div className="container-site flex h-16 shrink-0 items-center justify-between border-b border-border/50 bg-background/95 backdrop-blur-md">
            <span className="text-xl font-semibold text-foreground">{SITE.name}</span>
            <button
              type="button"
              onClick={onClose}
              className="rounded-md p-2 text-foreground"
              aria-label="Close menu"
            >
              ✕
            </button>
          </div>

          <nav className="container-site mt-8 flex min-h-0 flex-1 flex-col gap-6 overflow-y-auto overscroll-contain bg-background/95 pb-12">
            {NAV.map((group, gi) => (
              <motion.div
                key={group.label}
                initial={reducedMotion ? false : { opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: gi * 0.05 }}
              >
                {group.items ? (
                  <>
                    <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                      {group.label}
                    </p>
                    <ul className="flex flex-col gap-2">
                      {group.items.map((item) => (
                        <li key={item.href}>
                          <Link
                            href={item.href}
                            onClick={onClose}
                            className="block py-2 text-lg font-medium text-foreground"
                          >
                            {item.label}
                          </Link>
                        </li>
                      ))}
                    </ul>
                  </>
                ) : (
                  <Link
                    href={group.href!}
                    onClick={onClose}
                    className="block py-2 text-lg font-medium text-foreground"
                  >
                    {group.label}
                  </Link>
                )}
              </motion.div>
            ))}

            <motion.div
              className="mt-4 flex flex-col gap-3"
              initial={reducedMotion ? false : { opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.3 }}
            >
              <Button variant="navCta" asChild>
                <Link href="/demo">Book a Demo</Link>
              </Button>
            </motion.div>
          </nav>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
