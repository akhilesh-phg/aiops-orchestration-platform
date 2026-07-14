export const SITE = {
  name: "Purplehornbill",
  title: "Purplehornbill — AI Agents That Run Your Infrastructure",
  description:
    "Production-grade AIOps platform with 8 specialized AI agents, human-in-the-loop controls, and deploy-anywhere flexibility.",
  url: process.env.NEXT_PUBLIC_SITE_URL ?? "https://purplehornbill.com",
  loginUrl: process.env.NEXT_PUBLIC_LOGIN_URL ?? "https://app.purplehornbill.com/login",
} as const;

export type NavItem = {
  label: string;
  href: string;
  description?: string;
};

export type NavGroup = {
  label: string;
  href?: string;
  items?: NavItem[];
};

export const NAV: NavGroup[] = [
  {
    label: "Platform",
    items: [
      { label: "Overview", href: "/platform/", description: "Architecture and capabilities" },
      { label: "AI Agents", href: "/platform/agents/", description: "8 specialized agents" },
      { label: "Connectors", href: "/platform/connectors/", description: "31+ integrations" },
      {
        label: "Security & Compliance",
        href: "/platform/security-compliance/",
        description: "SOC 2, ISO 27001, HIPAA",
      },
      { label: "Deployment", href: "/platform/deployment/", description: "Cloud, on-prem, hybrid" },
    ],
  },
  {
    label: "Solutions",
    items: [
      { label: "Enterprise", href: "/solutions/enterprise/", description: "Scale with confidence" },
      {
        label: "DevOps Teams",
        href: "/solutions/devops-teams/",
        description: "Automate without losing control",
      },
      {
        label: "Security Leaders",
        href: "/solutions/security-leaders/",
        description: "Compliance-first automation",
      },
    ],
  },
  { label: "Pricing", href: "/pricing/" },
  {
    label: "Resources",
    items: [
      { label: "Blog", href: "/resources/blog/", description: "Insights and updates" },
      { label: "Case Studies", href: "/resources/case-studies/", description: "Customer stories" },
    ],
  },
  { label: "Company", href: "/company/" },
];

export const AGENTS = [
  {
    id: "cicd",
    name: "CI/CD Agent",
    description: "Automates pipeline optimization, failure diagnosis, and deployment orchestration.",
    icon: "GitBranch",
  },
  {
    id: "infra",
    name: "Infrastructure Agent",
    description: "Provisions, scales, and remediates cloud and on-prem infrastructure.",
    icon: "Server",
  },
  {
    id: "monitoring",
    name: "Monitoring & Incident Agent",
    description: "Detects anomalies, correlates alerts, and drives incident resolution.",
    icon: "Activity",
  },
  {
    id: "security",
    name: "Security Agent",
    description: "Scans vulnerabilities, enforces policies, and remediates findings.",
    icon: "Shield",
  },
  {
    id: "cost",
    name: "Cost Optimization Agent",
    description: "Identifies waste, rightsizes resources, and forecasts spend.",
    icon: "DollarSign",
  },
  {
    id: "docs",
    name: "Documentation Agent",
    description: "Generates runbooks, architecture docs, and compliance evidence.",
    icon: "FileText",
  },
  {
    id: "testing",
    name: "Testing Agent",
    description: "Generates tests, runs suites, and triages failures autonomously.",
    icon: "TestTube",
  },
  {
    id: "release",
    name: "Release Agent",
    description: "Orchestrates releases with rollback, canary, and approval gates.",
    icon: "Rocket",
  },
] as const;

export const CONNECTORS = [
  "AWS", "Azure", "GCP", "Kubernetes", "Terraform", "Jenkins", "GitHub Actions",
  "ArgoCD", "Datadog", "Grafana", "PagerDuty", "Jira", "Slack", "Vault",
] as const;

export const METRICS = [
  { value: 31, suffix: "+", label: "Connectors" },
  { value: 8, suffix: "", label: "AI Agents" },
  { value: 6, suffix: "+", label: "Compliance Frameworks" },
  { value: 3, suffix: "", label: "Deployment Modes" },
] as const;

export const PRICING_TIERS = [
  {
    id: "starter",
    name: "Starter",
    price: "$499",
    period: "/month",
    description: "For small teams getting started with AI-powered DevOps.",
    features: [
      "Up to 3 AI agents",
      "10 connectors",
      "Advisory mode only",
      "Community support",
      "Cloud deployment",
    ],
    cta: "Start Free Trial",
    highlighted: false,
  },
  {
    id: "pro",
    name: "Pro",
    price: "$1,499",
    period: "/month",
    description: "For growing teams ready for supervised automation.",
    features: [
      "All 8 AI agents",
      "31+ connectors",
      "Advisory + Supervised modes",
      "Priority support",
      "Cloud or hybrid deployment",
      "Audit trail & compliance reports",
    ],
    cta: "Book a Demo",
    highlighted: true,
  },
  {
    id: "enterprise",
    name: "Enterprise",
    price: "Custom",
    period: "",
    description: "For organizations requiring full autonomy and on-prem deployment.",
    features: [
      "Everything in Pro",
      "Autonomous mode",
      "On-prem / air-gapped",
      "Dedicated CSM",
      "Custom SLAs",
      "SSO / SAML",
      "Custom connectors",
    ],
    cta: "Talk to Sales",
    highlighted: false,
  },
] as const;

export const SOCIAL_PROOF = [
  "Acme Corp", "TechFlow", "CloudNine", "DataStream", "SecureStack", "DevForge",
] as const;
