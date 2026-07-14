import { cn } from "@/lib/utils";

type CardProps = {
  children: React.ReactNode;
  className?: string;
  hover?: boolean;
};

export function Card({ children, className = "", hover = false }: CardProps) {
  return (
    <div
      className={cn(
        "rounded-xl bg-secondary/50 p-6 border border-border",
        hover && "transition-all duration-300 hover:-translate-y-1 hover:shadow-lg hover:border-primary/50",
        className
      )}
    >
      {children}
    </div>
  );
}
