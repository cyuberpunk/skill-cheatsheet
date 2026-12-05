import { Button as ButtonPrimitive } from "@base-ui/react/button";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

// Gaya Asana: pill 64px, tinggi tombol 48px, tanpa gradasi.
const buttonVariants = cva(
  "inline-flex shrink-0 items-center justify-center gap-2 rounded-4xl border text-base whitespace-nowrap no-underline transition-colors outline-none select-none disabled:pointer-events-none disabled:opacity-50 [&_svg]:pointer-events-none [&_svg]:shrink-0",
  {
    variants: {
      variant: {
        default: "border-primary bg-primary text-primary-foreground hover:border-steel hover:bg-steel",
        outline: "border-ink-2 bg-paper text-ink hover:bg-surface",
        secondary: "border-surface bg-surface text-ink hover:bg-sky",
        ghost: "border-transparent bg-transparent text-ink hover:bg-surface",
        link: "border-transparent bg-transparent text-ink underline decoration-2 underline-offset-4 hover:bg-sun",
      },
      size: {
        default: "min-h-12 px-6 py-2.5",
        sm: "min-h-9 px-4 py-1.5",
        lg: "min-h-14 px-8 py-3",
        icon: "size-10",
      },
    },
    defaultVariants: { variant: "default", size: "default" },
  },
);

function Button({
  className,
  variant = "default",
  size = "default",
  ...props
}: ButtonPrimitive.Props & VariantProps<typeof buttonVariants>) {
  return (
    <ButtonPrimitive
      data-slot="button"
      className={cn(buttonVariants({ variant, size, className }))}
      {...props}
    />
  );
}

export { Button, buttonVariants };
