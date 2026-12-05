import { CATALOG_MAIN, CATALOG_META, type CatalogItem } from "@/catalog";
import { OfficialButton } from "@/components/site/GitHub";
import { Section } from "@/components/site/Section";
import { SiteShell } from "@/components/site/SiteShell";
import { TONE_BG } from "@/data";
import { useT } from "@/i18n";
import { Rich } from "@/i18n/rich";

function Card({ item }: { item: CatalogItem }) {
  const { t, to } = useT();
  const text = t.catalogItems[item.slug];
  return (
    <li className="cv flex flex-col overflow-hidden rounded-md bg-paper shadow-card">
      <a href={to(`/catalog/${item.slug}`)} className="block no-underline">
        <img
          src={item.shot}
          width={960}
          height={600}
          loading="lazy"
          decoding="async"
          alt={t.catalog.shotAlt.replace("{name}", item.name)}
          className="block h-auto w-full border-b border-surface"
        />
      </a>
      <div className="flex flex-1 flex-col gap-2 p-5">
        <div className="flex items-center justify-between gap-3">
          <h3 className="min-w-0 truncate text-[18px] leading-[1.35] font-medium">{item.name}</h3>
          <span className={`shrink-0 rounded-4xl px-3 py-0.5 tabular-nums ${TONE_BG[item.tone]}`}>{text.countLabel}</span>
        </div>
        <p className="font-medium">
          {item.owner}/{item.repo}
        </p>
        <p className="text-steel">{text.builtFrom}</p>
        <p className="flex-1">{text.blurb}</p>
        <p className="mt-1 flex flex-wrap gap-x-4 gap-y-2">
          <a href={to(`/catalog/${item.slug}`)} className="text-ink underline decoration-2 underline-offset-4">
            {t.catalog.openCheatsheet}
          </a>
          {item.official.map((l, i) => (
            <OfficialButton key={l.href} link={l} label={text.official[i]} as="text" />
          ))}
        </p>
      </div>
    </li>
  );
}

export function CatalogIndexPage() {
  const { t } = useT();
  return (
    <SiteShell>
      <main id="main" className="pb-20">
        <Section id="catalog" eyebrow={t.catalog.eyebrow} title={<Rich text={t.catalog.title} />} lead={t.catalog.lead}>
          <ul className="m-0 grid list-none gap-5 p-0 sm:grid-cols-2 lg:grid-cols-3">
            {CATALOG_MAIN.map((item) => (
              <Card key={item.slug} item={item} />
            ))}
          </ul>
        </Section>

        <Section id="meta" eyebrow={t.catalog.metaEyebrow} title={<Rich text={t.catalog.metaTitle} />} lead={t.catalog.metaLead}>
          <ul className="m-0 grid list-none gap-5 p-0 sm:grid-cols-2 lg:grid-cols-3">
            {CATALOG_META.map((item) => (
              <Card key={item.slug} item={item} />
            ))}
          </ul>
        </Section>
      </main>
    </SiteShell>
  );
}
