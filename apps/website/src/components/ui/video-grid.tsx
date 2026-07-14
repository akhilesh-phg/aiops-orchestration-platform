"use client";

import { motion, useScroll, useTransform } from "framer-motion";
import { Activity, CheckCircle2, Zap } from "lucide-react";
import { useRef } from "react";

import { useReducedMotion } from "@/lib/use-reduced-motion";

const FLOATING_CARDS = [
  { icon: CheckCircle2, label: "98% incidents auto-resolved", position: "top-[8%] left-[4%]" },
  { icon: Zap, label: "12x faster deployments", position: "bottom-[18%] right-[2%]" },
  { icon: Activity, label: "Real-time observability", position: "top-[42%] right-[6%]" },
];

export function VideoGrid() {
  const containerRef = useRef<HTMLDivElement>(null);
  const reducedMotion = useReducedMotion();
  const { scrollYProgress } = useScroll({
    target: containerRef,
    offset: ["start end", "end start"],
  });
  const y = useTransform(scrollYProgress, [0, 1], reducedMotion ? [0, 0] : [0, -40]);
  const scale = useTransform(scrollYProgress, [0, 1], reducedMotion ? [1, 1] : [1, 0.96]);

  return (
    <motion.div
      ref={containerRef}
      style={{ y, scale }}
      className="relative aspect-[4/3] w-full max-w-xl lg:max-w-none"
      aria-hidden="true"
    >
      <div className="grid h-full grid-cols-3 grid-rows-3 gap-2 rounded-[var(--radius-lg)] p-2">
        {Array.from({ length: 9 }).map((_, i) => (
          <div
            key={i}
            className={`overflow-hidden rounded-[var(--radius-md)] ${
              i === 4 ? "col-span-1 row-span-1 ring-2 ring-primary/30" : ""
            }`}
          >
            <motion.div
              className="h-full w-full bg-gradient-to-br from-[hsl(var(--color-electric-violet)/0.4)] to-[hsl(var(--color-deep-indigo)/0.8)]"
              animate={reducedMotion ? {} : { opacity: [0.7, 1, 0.7] }}
              transition={{ duration: 3 + (i % 3), repeat: Infinity, ease: "easeInOut" }}
            />
          </div>
        ))}
      </div>

      <div className="pointer-events-none absolute inset-0 rounded-[var(--radius-lg)] bg-gradient-to-t from-[hsl(var(--color-deep-indigo)/0.3)] to-transparent" />

      {FLOATING_CARDS.map(({ icon: Icon, label, position }, index) => (
        <motion.div
          key={label}
          className={`absolute ${position} z-10 flex items-center gap-2 rounded-[var(--radius-md)] bg-surface/95 px-3 py-2 shadow-[var(--shadow-elevated)] backdrop-blur-sm`}
          initial={reducedMotion ? {} : { opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 + index * 0.15 }}
        >
          <Icon className="h-4 w-4 shrink-0 text-primary" aria-hidden="true" />
          <span className="text-xs font-semibold text-text-primary sm:text-sm">{label}</span>
        </motion.div>
      ))}
    </motion.div>
  );
}
