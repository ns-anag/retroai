import { type InputHTMLAttributes, forwardRef } from "react";
import { cn } from "../../lib/utils.ts";

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
}

const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ className, label, error, id, ...props }, ref) => {
    return (
      <div className="flex flex-col gap-1.5">
        {label && (
          <label
            htmlFor={id}
            className="text-sm font-medium text-starlight-300"
          >
            {label}
          </label>
        )}
        <input
          ref={ref}
          id={id}
          className={cn(
            "rounded-lg border bg-space-900 px-4 py-2 text-sm text-starlight-100",
            "placeholder:text-starlight-400/50",
            "focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-space-950",
            error
              ? "border-alert-500 focus:ring-alert-400"
              : "border-space-600/50 focus:ring-nebula-400",
            "disabled:opacity-50 disabled:cursor-not-allowed",
            className,
          )}
          {...props}
        />
        {error && <p className="text-xs text-alert-400">{error}</p>}
      </div>
    );
  },
);

Input.displayName = "Input";

export { Input };
export type { InputProps };
