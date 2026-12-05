import { Download, Maximize } from "reicon-react";
import { notFound } from "@tanstack/react-router";
import { catalogBySlug } from "@/catalog";
import { OfficialButton } from "@/components/site/GitHub";
import { Header } from "@/components/site/Header";
import { SkipLink } from "@/components/site/SkipLink";
import { buttonVariants } from "@/components/ui/button";
import { dicts, useT, type Locale } from "@/i18n";
import { Rich } from "@/i18n/rich";

export function loadItem(slug: string) {
  const item = catalogBySlug(slug);
  if (!item) throw notFound();
  return item;
}

export function detailMeta(locale: Locale, slug: string) {
  const item = catalogBySlug(slug);
  if (!item) return null;
  const d = dicts[locale];
  const text = d.catalogItems[item.slug];
  return {
    title: d.pages.detailTitle.replace("{name}", item.name),
    description: d.pages.detailDescription
      .replace("{repo}", `${item.owner}/${item.repo}`)
      .replace("{count}", text.countLabel)
      .replace("{from}", text.builtFrom),
  };
}

export function CatalogDetailPage({ slug }: { slug: string }) {
  const { locale, t, to } = useT();
  const item = loadItem(slug);
  const text = t.catalogItems[item.slug];
  const repoName = `${item.owner}/${item.repo}`;
  const openHref = item.asset;
  // Bukan .../index.html atau /cheatsheets/<slug>.html: keduanya di-307 oleh
  // Cloudflare static assets, dan atribut download ikut hilang setelah alih.
  const downloadHref = `/cheatsheets/${item.slug}-download`;
  const downloadName = `${item.slug}-cheatsheet.html`;
  return (
    <div className="flex min-h-dvh flex-col">
      <SkipLink />
      <Header />
      <main id="main" className="flex min-h-0 flex-1 flex-col">
        <section className="border-b border-surface bg-surface" aria-label={t.detail.sectionLabel}>
          <div className="mx-auto grid max-w-[1120px] gap-3 px-5 py-4 md:px-8">
            <p>
              <a href={to("/catalog")} className="text-ink underline decoration-2 underline-offset-4">
                {t.detail.crumb}
              </a>
              <span className="text-steel"> / {repoName}</span>
            </p>
            <p className="rounded-md bg-rose px-4 py-3" data-unofficial>
              <Rich text={t.detail.unofficial.replace("{repo}", repoName)} />
            </p>
            {locale === "en" ? (
              <p className="rounded-md bg-sky px-4 py-3" data-content-language="id">
                {t.detail.language}
              </p>
            ) : null}
            <div className="flex flex-wrap items-center gap-3">
              <span className="text-steel">{t.detail.official}</span>
              {item.official.map((l, i) => (
                <OfficialButton key={l.href} link={l} label={text.official[i]} />
              ))}
            </div>
            <div className="flex flex-wrap items-center gap-3">
              <a
                href={openHref}
                target="_blank"
                rel="noopener noreferrer"
                data-action="open-full"
                className={buttonVariants({ variant: "outline", size: "sm" })}
              >
                <Maximize size={16} aria-hidden="true" />
                {t.detail.openFull}
              </a>
              <a
                href={downloadHref}
                download={downloadName}
                data-action="download"
                className={buttonVariants({ variant: "outline", size: "sm" })}
              >
                <Download size={16} aria-hidden="true" />
                {t.detail.download}
              </a>
            </div>
          </div>
        </section>
        <iframe
          title={t.detail.frameTitle.replace("{name}", item.name)}
          src={item.asset}
          lang="id"
          className="min-h-[70vh] w-full flex-1 border-0 bg-paper"
          allow="clipboard-read; clipboard-write"
        />
      </main>
    </div>
  );
}
