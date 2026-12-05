import { Flow } from "@/components/site/Flow";
import { InsideGrid } from "@/components/site/Inside";
import { Section } from "@/components/site/Section";
import { SiteShell } from "@/components/site/SiteShell";
import { useT } from "@/i18n";
import { Rich } from "@/i18n/rich";

export function HowItWorkPage() {
  const { t } = useT();
  return (
    <SiteShell>
      <main id="main" className="pb-20">
        <Flow />
        <Section id="agents-hook" eyebrow={t.how.agentsEyebrow} title={<Rich text={t.how.agentsTitle} />} lead={t.how.agentsLead}>
          <InsideGrid only={["reader", "verifier", "hook", "scripts", "skill"]} />
        </Section>
      </main>
    </SiteShell>
  );
}
