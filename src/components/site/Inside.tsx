import { Section } from "@/components/site/Section";
import { INSIDE, TONE_BG, type InsideId } from "@/data";
import { useT } from "@/i18n";
import { Rich } from "@/i18n/rich";

export function InsideGrid({ only }: { only?: InsideId[] }) {
  const { t } = useT();
  const items = only ? INSIDE.filter((c) => only.includes(c.id)) : INSIDE;
  return (
    <ul className="m-0 grid list-none gap-4 p-0 md:grid-cols-2 lg:grid-cols-3">
      {items.map((c) => (
        <li key={c.id} className="flex flex-col gap-3 rounded-md bg-paper p-5 shadow-card">
          <span className={`w-fit rounded-4xl px-3 py-1 ${TONE_BG[c.tone]}`}>{t.inside.kinds[c.kind]}</span>
          <h3 className="text-[18px] leading-[1.35] font-medium">{t.inside.items[c.id].name}</h3>
          <p className="flex-1">{t.inside.items[c.id].text}</p>
          <code className="w-fit max-w-full break-words">{c.tag}</code>
        </li>
      ))}
    </ul>
  );
}

export function Inside() {
  const { t } = useT();
  return (
    <Section id="inside" eyebrow={t.inside.eyebrow} title={<Rich text={t.inside.title} />} lead={t.inside.lead}>
      <InsideGrid />
      <p className="mt-5 max-w-[70ch] text-steel">
        <Rich text={t.inside.note} />
      </p>
    </Section>
  );
}
