"use client";

import { useInView, useMotionValue, useSpring } from "framer-motion";
import { useEffect, useRef, useState } from "react";

import { useReducedMotion } from "@/lib/use-reduced-motion";

type AnimatedCounterProps = {
  value: number;
  suffix?: string;
  label: string;
};

export function AnimatedCounter({ value, suffix = "", label }: AnimatedCounterProps) {
  const ref = useRef<HTMLDivElement>(null);
  const inView = useInView(ref, { once: true });
  const reducedMotion = useReducedMotion();
  const motionValue = useMotionValue(0);
  const spring = useSpring(motionValue, { duration: reducedMotion ? 0 : 2000, bounce: 0 });
  const [display, setDisplay] = useState(reducedMotion ? value : 0);

  useEffect(() => {
    if (inView) motionValue.set(value);
  }, [inView, motionValue, value]);

  useEffect(() => {
    const unsub = spring.on("change", (v) => setDisplay(Math.round(v)));
    return unsub;
  }, [spring]);

  return (
    <div ref={ref} className="text-center">
      <p
        className="font-heading text-5xl font-bold text-primary md:text-6xl"
        aria-label={`${value}${suffix} ${label}`}
      >
        <span aria-hidden="true">
          {display}
          {suffix}
        </span>
      </p>
      <p className="mt-2 text-muted-foreground">{label}</p>
    </div>
  );
}
