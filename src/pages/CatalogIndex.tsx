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
  const badge = "countBadge" in text && text.countBadge ? text.countBadge : text.countLabel;
  return (
    <li className="cv flex h-full flex-col overflow-hidden rounded-md bg-paper shadow-card">
      <a href={to(`/catalog/${item.slug}`)} className="block no-underline">
        <img
          src={item.shot}
          width={960}
          height={600}
          loading="lazy"
          decoding="async"
          alt={t.catalog.shotAlt.replace("{name}", item.name)}
          className="block aspect-[8/5] h-auto w-full border-b border-surface object-cover object-top"
        />
      </a>
      <div className="flex flex-1 flex-col p-5">
        <h3 className="text-[20px] leading-[1.3] font-medium break-words">{item.name}</h3>
        <span
          className={`mt-2 w-fit rounded-4xl px-2.5 py-0.5 text-[14px] leading-[1.45] tabular-nums ${TONE_BG[item.tone]}`}
          title={"countBadge" in text && text.countBadge ? text.countLabel : undefined}
        >
          {badge}
        </span>
        <p className="mt-3 text-[14px] leading-[1.45] font-medium text-steel">
          {item.owner}/{item.repo}
        </p>
        <p className="mt-2 line-clamp-4 flex-1 text-[14px] leading-[1.5] md:text-[16px]">{text.blurb}</p>
        <div className="mt-4 flex items-center gap-1">
          <a
            href={to(`/catalog/${item.slug}`)}
            className="font-bold text-ink no-underline"
          >
            {t.catalog.openCheatsheet}
          </a>
          <span className="ml-auto flex items-center">
            {item.official.map((l, i) => (
              <OfficialButton key={l.href} link={l} label={text.official[i]} as="plain" />
            ))}
          </span>
        </div>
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
          <ul className="m-0 grid list-none items-stretch gap-5 p-0 sm:grid-cols-2 lg:grid-cols-3">
            {CATALOG_MAIN.map((item) => (
              <Card key={item.slug} item={item} />
            ))}
          </ul>
        </Section>

        <Section id="meta" eyebrow={t.catalog.metaEyebrow} title={<Rich text={t.catalog.metaTitle} />} lead={t.catalog.metaLead}>
          <ul className="m-0 grid list-none items-stretch gap-5 p-0 sm:grid-cols-2 lg:grid-cols-3">
            {CATALOG_META.map((item) => (
              <Card key={item.slug} item={item} />
            ))}
          </ul>
        </Section>
      </main>
    </SiteShell>
  );
}
