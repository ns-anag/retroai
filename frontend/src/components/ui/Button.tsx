import { type ButtonHTMLAttributes, forwardRef } from "react";
import { cn } from "../../lib/utils.ts";

type Variant = "primary" | "secondary" | "ghost" | "danger";
type Size = "sm" | "md" | "lg";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: Size;
}

const variantStyles: Record<Variant, string> = {
  primary:
    "bg-nebula-600 text-white hover:bg-nebula-500 focus:ring-nebula-400 border-nebula-500/50",
  secondary:
    "bg-space-700 text-starlight-200 hover:bg-space-600 focus:ring-nebula-400 border-space-500/50",
  ghost:
    "bg-transparent text-starlight-300 hover:bg-space-700 hover:text-starlight-100 focus:ring-nebula-400 border-transparent",
  danger:
    "bg-alert-600 text-white hover:bg-alert-500 focus:ring-alert-400 border-alert-500/50",
};

const sizeStyles: Record<Size, string> = {
  sm: "px-3 py-1.5 text-xs",
  md: "px-4 py-2 text-sm",
  lg: "px-6 py-3 text-base",
};

const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "primary", size = "md", disabled, ...props }, ref) => {
    return (
      <button
        ref={ref}
        className={cn(
          "inline-flex items-center justify-center gap-2 rounded-lg border font-medium",
          "transition-all duration-200 ease-out",
          "focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-space-950",
          "disabled:opacity-50 disabled:cursor-not-allowed disabled:pointer-events-none",
          variantStyles[variant],
          sizeStyles[size],
          className,
        )}
        disabled={disabled}
        {...props}
      />
    );
  },
);

Button.displayName = "Button";

export { Button };
export type { ButtonProps };
