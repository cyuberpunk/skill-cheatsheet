import { Section } from "@/components/site/Section";
import { buttonVariants } from "@/components/ui/button";
import { FLOW_NEW, TONE_BG } from "@/data";
import { useT } from "@/i18n";
import { Rich } from "@/i18n/rich";

export function HowTeaser() {
  const { t, to } = useT();
  return (
    <Section id="how" eyebrow={t.how.eyebrow} title={<Rich text={t.how.title} />} lead={t.how.teaserLead}>
      <ol className="m-0 grid list-none gap-3 p-0 sm:grid-cols-2 lg:grid-cols-4">
        {FLOW_NEW.map((n, i) => (
          <li key={n.id} className={`flex flex-col gap-2 rounded-md border-[1.5px] border-ink-2 p-5 ${TONE_BG[n.tone]}`}>
            <span className="text-steel">{i + 1}</span>
            <b className="text-[18px] leading-[1.35] font-medium">{t.how.flow[n.id].label}</b>
            <p className="text-[14px] leading-[1.45]">{t.how.flow[n.id].brief}</p>
          </li>
        ))}
      </ol>
      <p className="mt-6">
        <a href={to("/how-it-work")} className={buttonVariants({ variant: "default" })}>
          {t.how.teaserLink}
        </a>
      </p>
    </Section>
  );
}
