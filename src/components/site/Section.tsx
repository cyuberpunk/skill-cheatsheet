import type { ReactNode } from "react";

export function Section({
  id,
  eyebrow,
  title,
  lead,
  children,
}: {
  id: string;
  eyebrow: string;
  title: ReactNode;
  lead?: ReactNode;
  children: ReactNode;
}) {
  return (
    <section id={id} className="pt-20 md:pt-28">
      <div className="mx-auto max-w-[1120px] px-5 md:px-8">
        <div className="mb-8 max-w-[720px] md:mb-12">
          <p className="mb-3 text-steel">{eyebrow}</p>
          <h2 className="text-[28px] leading-[1.2] tracking-[-0.01em] md:text-[34px]">{title}</h2>
          {lead ? <p className="mt-4 max-w-[65ch] text-steel">{lead}</p> : null}
        </div>
        {children}
      </div>
    </section>
  );
}
