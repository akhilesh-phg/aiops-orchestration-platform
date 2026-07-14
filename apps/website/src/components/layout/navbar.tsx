"use client";

import * as React from "react";
import Link from "next/link";
import { List, X } from "@phosphor-icons/react";
import { Button } from "@/components/ui/button";
import { MobileNav } from "@/components/layout/mobile-nav";
import { cn } from "@/lib/utils";
import { useMediaQuery } from "@/lib/use-media-query";
import { motion, useScroll, useMotionValueEvent } from "framer-motion";
import {
  NavigationMenu,
  NavigationMenuContent,
  NavigationMenuItem,
  NavigationMenuLink,
  NavigationMenuList,
  NavigationMenuTrigger,
  navigationMenuTriggerStyle,
} from "@/components/ui/navigation-menu";

const platformLinks = [
  { title: "Overview", href: "/platform", description: "Learn about the AIOps platform architecture." },
  { title: "AI Agents", href: "/platform/agents", description: "Discover the 8 specialized AI agents." },
  { title: "Connectors", href: "/platform/connectors", description: "Integrate with 31+ native tools." },
  { title: "Security & Compliance", href: "/platform/security-compliance", description: "Enterprise security by design." },
  { title: "Deployment", href: "/platform/deployment", description: "Cloud, on-prem, hybrid, or air-gapped." },
];

const solutionsLinks = [
  { title: "Enterprise", href: "/solutions/enterprise", description: "Scale DevOps automation globally." },
  { title: "DevOps Teams", href: "/solutions/devops-teams", description: "Automate your infrastructure operations." },
  { title: "Security Leaders", href: "/solutions/security-leaders", description: "Compliance-first automation." },
];

const resourcesLinks = [
  { title: "Blog", href: "/resources/blog", description: "Latest news and insights." },
  { title: "Case Studies", href: "/resources/case-studies", description: "See how others use our platform." },
];

export function Navbar() {
  const { scrollY } = useScroll();
  const [hidden, setHidden] = React.useState(false);
  const [activeTab, setActiveTab] = React.useState<string | null>(null);
  const [mobileOpen, setMobileOpen] = React.useState(false);
  const isMobile = useMediaQuery("(max-width: 767px)");
  const isMobileRef = React.useRef(isMobile);
  const mobileOpenRef = React.useRef(mobileOpen);

  const [isScrolled, setIsScrolled] = React.useState(false);

  React.useEffect(() => {
    isMobileRef.current = isMobile;
  }, [isMobile]);

  React.useEffect(() => {
    mobileOpenRef.current = mobileOpen;
  }, [mobileOpen]);

  React.useEffect(() => {
    document.body.style.overflow = mobileOpen ? "hidden" : "";
    return () => {
      document.body.style.overflow = "";
    };
  }, [mobileOpen]);

  useMotionValueEvent(scrollY, "change", (latest) => {
    const previous = scrollY.getPrevious() ?? 0;

    if (latest > 20) {
      setIsScrolled(true);
    } else {
      setIsScrolled(false);
    }

    if (isMobileRef.current || mobileOpenRef.current) {
      setHidden(false);
      return;
    }

    if (latest > previous && latest > 50) {
      setHidden(true);
    } else {
      setHidden(false);
    }
  });

  const getTabClass = (tabName: string) => cn(
    "bg-transparent text-muted-foreground hover:text-foreground hover:bg-transparent focus:bg-transparent data-[state=open]:bg-transparent data-[active]:bg-transparent uppercase tracking-widest text-sm transition-all duration-300",
    activeTab === tabName && "text-foreground [text-shadow:0_0_12px_rgba(255,255,255,0.5)]"
  );

  return (
    <>
    <motion.header 
      variants={{
        visible: { y: 0 },
        hidden: { y: "-100%" },
      }}
      animate={hidden ? "hidden" : "visible"}
      transition={{ duration: 0.35, ease: "easeInOut" }}
      className={cn(
        "fixed top-0 left-0 right-0 z-50 flex justify-between items-center px-4 sm:px-8 lg:px-16 py-4 md:py-5 pointer-events-auto transition-colors duration-300",
        isScrolled || mobileOpen
          ? "bg-background/90 backdrop-blur-md border-b border-border/50"
          : "bg-transparent border-b border-transparent"
      )}
    >
      <div className="flex items-center">
        <Link href="/" className="text-foreground text-xl font-semibold tracking-tight">
          Purplehornbill
        </Link>
      </div>

      <div className="hidden md:flex items-center">
        <NavigationMenu>
          <NavigationMenuList className="gap-2">
            <NavigationMenuItem>
              <NavigationMenuTrigger 
                className={getTabClass("Platform")}
                onClick={() => setActiveTab("Platform")}
              >
                Platform
              </NavigationMenuTrigger>
              <NavigationMenuContent>
                <ul className="grid w-[400px] gap-3 p-4 md:w-[500px] md:grid-cols-2 lg:w-[600px] bg-background border-border">
                  {platformLinks.map((link) => (
                    <ListItem key={link.title} title={link.title} href={link.href}>
                      {link.description}
                    </ListItem>
                  ))}
                </ul>
              </NavigationMenuContent>
            </NavigationMenuItem>

            <NavigationMenuItem>
              <NavigationMenuTrigger 
                className={getTabClass("Solutions")}
                onClick={() => setActiveTab("Solutions")}
              >
                Solutions
              </NavigationMenuTrigger>
              <NavigationMenuContent>
                <ul className="grid w-[400px] gap-3 p-4 md:w-[500px] md:grid-cols-2 lg:w-[600px] bg-background border-border">
                  {solutionsLinks.map((link) => (
                    <ListItem key={link.title} title={link.title} href={link.href}>
                      {link.description}
                    </ListItem>
                  ))}
                </ul>
              </NavigationMenuContent>
            </NavigationMenuItem>

            <NavigationMenuItem>
              <NavigationMenuLink asChild>
                <Link
                  href="/pricing"
                  className={cn(navigationMenuTriggerStyle(), getTabClass("Pricing"))}
                  onClick={() => setActiveTab("Pricing")}
                >
                  Pricing
                </Link>
              </NavigationMenuLink>
            </NavigationMenuItem>

            <NavigationMenuItem>
              <NavigationMenuTrigger 
                className={getTabClass("Resources")}
                onClick={() => setActiveTab("Resources")}
              >
                Resources
              </NavigationMenuTrigger>
              <NavigationMenuContent>
                <ul className="grid w-[400px] gap-3 p-4 md:w-[500px] md:grid-cols-2 lg:w-[600px] bg-background border-border">
                  {resourcesLinks.map((link) => (
                    <ListItem key={link.title} title={link.title} href={link.href}>
                      {link.description}
                    </ListItem>
                  ))}
                </ul>
              </NavigationMenuContent>
            </NavigationMenuItem>

            <NavigationMenuItem>
              <NavigationMenuLink asChild>
                <Link
                  href="/company"
                  className={cn(navigationMenuTriggerStyle(), getTabClass("Company"))}
                  onClick={() => setActiveTab("Company")}
                >
                  Company
                </Link>
              </NavigationMenuLink>
            </NavigationMenuItem>
          </NavigationMenuList>
        </NavigationMenu>
      </div>

      <div className="flex items-center gap-2">
        <Button
          variant="navCta"
          size="lg"
          className="hidden md:inline-flex rounded-lg uppercase text-xs tracking-widest px-6"
          asChild
        >
          <Link href="/demo">Book a Demo</Link>
        </Button>
        <button
          type="button"
          className="inline-flex items-center justify-center rounded-md p-2 text-foreground md:hidden"
          onClick={() => setMobileOpen((open) => !open)}
          aria-expanded={mobileOpen}
          aria-controls="mobile-navigation"
          aria-label={mobileOpen ? "Close menu" : "Open menu"}
        >
          {mobileOpen ? <X size={24} weight="bold" /> : <List size={24} weight="bold" />}
        </button>
      </div>
    </motion.header>
    <MobileNav open={mobileOpen} onClose={() => setMobileOpen(false)} />
    </>
  );
}

const ListItem = React.forwardRef<
  React.ElementRef<"a">,
  React.ComponentPropsWithoutRef<"a">
>(({ className, title, children, ...props }, ref) => {
  return (
    <li>
      <NavigationMenuLink asChild>
        <a
          ref={ref}
          className={cn(
            "block select-none space-y-1 rounded-md p-3 leading-none no-underline outline-none transition-colors hover:bg-accent hover:text-accent-foreground focus:bg-accent focus:text-accent-foreground",
            className
          )}
          {...props}
        >
          <div className="text-sm font-medium leading-none">{title}</div>
          <p className="line-clamp-2 text-sm leading-snug text-muted-foreground">
            {children}
          </p>
        </a>
      </NavigationMenuLink>
    </li>
  );
});
ListItem.displayName = "ListItem";
