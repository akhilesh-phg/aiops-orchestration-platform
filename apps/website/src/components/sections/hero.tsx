"use client";

import React from "react";
import Link from "next/link";
import { SplineBackground } from "@/components/ui/spline-background";

export function HeroSection() {
  return (
    <section className="relative flex min-h-[100dvh] items-end overflow-hidden bg-hero-bg touch-pan-y">
      <SplineBackground />
      
      <div className="relative z-10 pointer-events-none w-full max-w-[90%] sm:max-w-md lg:max-w-2xl px-6 md:px-10 pb-10 md:pb-10 pt-32">
        <h1 
          className="text-[clamp(3rem,8vw,6rem)] font-bold leading-[1.05] tracking-[-0.05em] text-foreground mb-2 md:mb-4 uppercase opacity-0 animate-fade-up"
          style={{ animationDelay: "0.2s" }}
        >
          Autonomous <span className="text-primary">AI</span>Ops
        </h1>
        
        <p 
          className="text-foreground/80 text-[clamp(1.125rem,2.5vw,1.875rem)] font-light mb-3 md:mb-6 opacity-0 animate-fade-up"
          style={{ animationDelay: "0.4s" }}
        >
          AI Agents That Run Your Infrastructure
        </p>
        
        <p 
          className="text-muted-foreground text-[clamp(0.875rem,1.5vw,1.25rem)] font-light mb-4 md:mb-8 opacity-0 animate-fade-up"
          style={{ animationDelay: "0.55s" }}
        >
          Production-grade automation with human-in-the-loop controls, confidence scoring, and deploy-anywhere flexibility for enterprise DevOps teams.
        </p>
        
        <div 
          className="flex flex-wrap gap-3 font-bold opacity-0 animate-fade-up pointer-events-auto"
          style={{ animationDelay: "0.7s" }}
        >
          <Link href="/demo" className="bg-primary text-primary-foreground px-6 py-3 md:px-8 md:py-4 text-sm rounded-sm cursor-pointer hover:brightness-110 transition-all active:scale-[0.97]">
            Book a Demo
          </Link>
          <Link href="/platform" className="bg-white text-background px-6 py-3 md:px-8 md:py-4 text-sm rounded-sm cursor-pointer hover:brightness-90 transition-all active:scale-[0.97]">
            See Platform
          </Link>
        </div>
        
        <p 
          className="text-muted-foreground/60 text-xs font-light mt-4 md:mt-6 opacity-0 animate-fade-up"
          style={{ animationDelay: "0.85s" }}
        >
          Compliance-first automation
        </p>
      </div>
    </section>
  );
}
