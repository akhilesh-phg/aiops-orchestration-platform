import { CtaSection } from "@/components/sections/cta-section";
import { Differentiators } from "@/components/sections/differentiators";
import { FeatureGrid } from "@/components/sections/feature-grid";
import { HeroSection } from "@/components/sections/hero";
import { HowItWorks } from "@/components/sections/how-it-works";
import { Metrics } from "@/components/sections/metrics";
import { SecuritySection } from "@/components/sections/security-section";

export default function HomePage() {
  return (
    <div className="bg-hero-bg min-h-screen">
      <HeroSection />
      <FeatureGrid />
      <HowItWorks />
      <Differentiators />
      <SecuritySection />
      <Metrics />
      <CtaSection />
    </div>
  );
}
