import type { ReactNode } from "react";
import { AsciiWave } from "@/components/site/AsciiWave";
import { Footer } from "@/components/site/Footer";
import { Header } from "@/components/site/Header";
import { SkipLink } from "@/components/site/SkipLink";

export function SiteShell({
  children,
  footer = true,
  heroWave = false,
}: {
  children: ReactNode;
  footer?: boolean;
  heroWave?: boolean;
}) {
  return (
    <div className="relative">
      <SkipLink />
      {heroWave ? (
        <AsciiWave interactive className="absolute inset-x-0 top-0 z-0 h-[100svh] w-full" />
      ) : null}
      <Header />
      <div className={heroWave ? "relative z-10" : undefined}>{children}</div>
      {footer ? <Footer /> : null}
    </div>
  );
}
