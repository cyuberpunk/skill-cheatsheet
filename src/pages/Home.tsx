import { CatalogTeaser } from "@/components/site/CatalogTeaser";
import { Faq } from "@/components/site/Faq";
import { Hero } from "@/components/site/Hero";
import { HowTeaser } from "@/components/site/HowTeaser";
import { Inside } from "@/components/site/Inside";
import { Install } from "@/components/site/Install";
import { Quality } from "@/components/site/Quality";
import { SiteShell } from "@/components/site/SiteShell";

export function HomePage() {
  return (
    <SiteShell heroWave>
      <main id="main">
        <Hero />
        <HowTeaser />
        <Inside />
        <CatalogTeaser />
        <Quality />
        <Install />
        <Faq />
      </main>
    </SiteShell>
  );
}
