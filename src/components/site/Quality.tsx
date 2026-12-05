import { Section } from "@/components/site/Section";
import { GATE_IDS } from "@/data";
import { useT } from "@/i18n";
import { Rich } from "@/i18n/rich";

export function Quality() {
  const { t } = useT();
  return (
    <Section id="quality" eyebrow={t.quality.eyebrow} title={<Rich text={t.quality.title} />} lead={t.quality.lead}>
      <ul className="m-0 mx-auto grid list-none gap-4 p-0 sm:grid-cols-2 lg:grid-cols-4">
        {GATE_IDS.map((id, i) => {
          const g = t.quality.gates[id];
          return (
            <li key={id} className="flex flex-col items-center gap-2 rounded-md bg-paper p-5 text-center shadow-card">
              <span
                className={`flex h-12 w-fit min-w-12 items-center justify-center rounded-md px-3 text-xl font-medium tabular-nums ${["bg-sun", "bg-sky", "bg-mint", "bg-rose", "bg-lilac"][i % 5]}`}
              >
                {g.k}
              </span>
              <h3 className="text-[18px] leading-[1.35] font-medium">{g.t}</h3>
              <p className="text-steel">{g.d}</p>
            </li>
          );
        })}
      </ul>
    </Section>
  );
}
