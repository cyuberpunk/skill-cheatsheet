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
    <section id={id} className="pt-16 md:pt-24">
      <div className="mx-auto max-w-[1120px] px-5 md:px-8">
        <div className="mb-6 max-w-[720px] md:mb-8">
          <p className="mb-2 text-[14px] leading-[1.45] text-steel">{eyebrow}</p>
          <h2 className="text-[26px] leading-[1.2] tracking-[-0.015em] md:text-[32px]">{title}</h2>
          {lead ? <p className="mt-3 max-w-[65ch] text-[18px] leading-[1.45] text-steel">{lead}</p> : null}
        </div>
        {children}
      </div>
    </section>
  );
}
