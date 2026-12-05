import type { ReactNode } from "react";
import { Footer } from "@/components/site/Footer";
import { Header } from "@/components/site/Header";
import { SkipLink } from "@/components/site/SkipLink";

export function SiteShell({
  children,
  footer = true,
}: {
  children: ReactNode;
  footer?: boolean;
}) {
  return (
    <>
      <SkipLink />
      <Header />
      {children}
      {footer ? <Footer /> : null}
    </>
  );
}
