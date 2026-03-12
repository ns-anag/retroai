import { type HTMLAttributes, forwardRef } from "react";
import { cn } from "../../lib/utils.ts";

type BadgeVariant = "default" | "success" | "warning" | "danger" | "info";

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: BadgeVariant;
}

const variantStyles: Record<BadgeVariant, string> = {
  default: "bg-space-600/50 text-starlight-300 border-space-500/30",
  success: "bg-plasma-600/20 text-plasma-400 border-plasma-500/30",
  warning: "bg-warning-600/20 text-warning-400 border-warning-500/30",
  danger: "bg-alert-600/20 text-alert-400 border-alert-500/30",
  info: "bg-nebula-600/20 text-nebula-400 border-nebula-500/30",
};

const Badge = forwardRef<HTMLSpanElement, BadgeProps>(
  ({ className, variant = "default", ...props }, ref) => {
    return (
      <span
        ref={ref}
        className={cn(
          "inline-flex items-center rounded-md border px-2 py-0.5 text-xs font-medium",
          variantStyles[variant],
          className,
        )}
        {...props}
      />
    );
  },
);

Badge.displayName = "Badge";

export { Badge };
export type { BadgeProps, BadgeVariant };
