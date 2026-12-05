import { CATALOG_MAIN, CATALOG_META } from "@/catalog";
import { Section } from "@/components/site/Section";
import { buttonVariants } from "@/components/ui/button";
import { TONE_BG } from "@/data";
import { useT } from "@/i18n";
import { Rich } from "@/i18n/rich";

export function CatalogTeaser() {
  const { t, to } = useT();
  const max = Math.max(...CATALOG_MAIN.map((s) => s.count));
  const names = CATALOG_META.map((x) => x.name).join(t.catalogTeaser.and);
  return (
    <Section id="catalog" eyebrow={t.catalogTeaser.eyebrow} title={<Rich text={t.catalogTeaser.title} />} lead={t.catalogTeaser.lead}>
      <ul className="m-0 grid list-none gap-3.5 p-0">
        {CATALOG_MAIN.map((s) => (
          <li key={s.slug} className="grid gap-1.5">
            <div className="flex items-baseline justify-between gap-3">
              <a href={to(`/catalog/${s.slug}`)} className="min-w-0 truncate text-ink no-underline hover:underline">
                {s.owner}/{s.repo}
              </a>
              <b className="tabular-nums">{s.count}</b>
            </div>
            <div className="h-3 rounded-4xl bg-surface" aria-hidden="true">
              <div
                className={`h-3 rounded-4xl border border-ink-2 ${TONE_BG[s.tone]}`}
                style={{ width: `${Math.max(6, (s.count / max) * 100)}%` }}
              />
            </div>
          </li>
        ))}
      </ul>
      <p className="mt-3 text-steel">{t.catalogTeaser.metaNote.replace("{names}", names)}</p>
      <p className="mt-6">
        <a href={to("/catalog")} className={buttonVariants({ variant: "default" })}>
          {t.catalogTeaser.open}
        </a>
      </p>
    </Section>
  );
}
