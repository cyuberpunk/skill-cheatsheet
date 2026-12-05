import { Section } from "@/components/site/Section";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";
import { GATE_IDS, PALETTE } from "@/data";
import { useT } from "@/i18n";
import { Rich } from "@/i18n/rich";

export function Quality() {
  const { t } = useT();
  return (
    <Section id="quality" eyebrow={t.quality.eyebrow} title={<Rich text={t.quality.title} />} lead={t.quality.lead}>
      <ul className="m-0 grid list-none gap-4 p-0 sm:grid-cols-2 lg:grid-cols-4">
        {GATE_IDS.map((id, i) => {
          const g = t.quality.gates[id];
          return (
            <li key={id} className="flex flex-col gap-2 rounded-md bg-paper p-5 shadow-card">
              <span
                className={`flex h-12 w-fit min-w-12 items-center justify-center rounded-md px-3 text-xl font-medium tabular-nums ${["bg-sun", "bg-sky", "bg-mint", "bg-rose", "bg-lilac"][i % 5]}`}
              >
                {g.k}
              </span>
              <h3 className="text-base font-medium">{g.t}</h3>
              <p className="text-steel">{g.d}</p>
            </li>
          );
        })}
      </ul>

      <div className="mt-10 rounded-md bg-surface p-6">
        <h3 className="mb-1 text-lg font-medium">{t.quality.paletteTitle}</h3>
        <p className="mb-5 text-steel">{t.quality.paletteHint}</p>
        <TooltipProvider>
          <ul className="m-0 flex list-none flex-wrap gap-3 p-0">
            {PALETTE.map((c) => (
              <li key={c.hex}>
                <Tooltip>
                  <TooltipTrigger
                    aria-label={`${t.quality.palette[c.id]} ${c.hex}`}
                    className="block size-14 rounded-md border border-ink-2 outline-none"
                    style={{ background: c.hex }}
                  />
                  <TooltipContent>
                    {t.quality.palette[c.id]} <span className="font-mono">{c.hex.toLowerCase()}</span>
                  </TooltipContent>
                </Tooltip>
              </li>
            ))}
          </ul>
        </TooltipProvider>
      </div>
    </Section>
  );
}
