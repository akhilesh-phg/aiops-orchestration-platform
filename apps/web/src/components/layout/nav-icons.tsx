import {
  Activity,
  Bot,
  Brain,
  CheckCircle,
  FileText,
  LayoutDashboard,
  Plug,
  Scale,
  Settings,
  Share2,
  Shield,
  Zap,
  type LucideIcon,
} from "lucide-react";

const ICONS: Record<string, LucideIcon> = {
  "layout-dashboard": LayoutDashboard,
  bot: Bot,
  "check-circle": CheckCircle,
  activity: Activity,
  plug: Plug,
  "share-2": Share2,
  "file-text": FileText,
  brain: Brain,
  shield: Shield,
  scale: Scale,
  settings: Settings,
  zap: Zap,
};

export function NavIcon({ name, className }: { name: string; className?: string }) {
  const Icon = ICONS[name] ?? LayoutDashboard;
  return <Icon className={className} />;
}
