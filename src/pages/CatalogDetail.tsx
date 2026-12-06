import { ArrowLeft, Download, Maximize } from "reicon-react";
import { notFound } from "@tanstack/react-router";
import { catalogBySlug } from "@/catalog";
import { OfficialButton } from "@/components/site/GitHub";
import { Header } from "@/components/site/Header";
import { SkipLink } from "@/components/site/SkipLink";
import { buttonVariants } from "@/components/ui/button";
import { dicts, useT, type Locale } from "@/i18n";
import { cn } from "@/lib/utils";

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

const iconBtn = cn(buttonVariants({ variant: "outline", size: "icon" }), "size-11 min-h-11 rounded-full");

function sourceName(label: string) {
  const m = label.match(/\(([^)]+)\)\s*$/);
  return m ? m[1] : label;
}

function officialAria(kind: "github" | "home" | "bulletin" | "npm", label: string, t: { officialGithub: string; officialHome: string; officialBulletin: string; officialNpm: string }) {
  if (kind === "github") return t.officialGithub.replace("{name}", sourceName(label));
  if (kind === "home") return t.officialHome.replace("{name}", sourceName(label));
  if (kind === "npm") return t.officialNpm.replace("{name}", label);
  return t.officialBulletin.replace("{name}", label);
}


export function CatalogDetailPage({ slug }: { slug: string }) {
  const { t, to } = useT();
  const item = loadItem(slug);
  const text = t.catalogItems[item.slug];
  const repoName = `${item.owner}/${item.repo}`;
  const openHref = item.asset;
  // Bukan .../index.html atau /cheatsheets/<slug>.html: keduanya di-307 oleh
  // Cloudflare static assets, dan atribut download ikut hilang setelah alih.
  const downloadHref = `/cheatsheets/${item.slug}-download`;
  const downloadName = `${item.slug}-cheatsheet.html`;
  return (
    <div className="flex h-dvh flex-col overflow-x-hidden">
      <SkipLink />
      <Header />
      <main id="main" className="flex min-h-0 flex-1 flex-col">
        <section className="shrink-0" aria-label={t.detail.sectionLabel}>
          <div className="mx-auto flex max-w-[1120px] flex-wrap items-center gap-x-3 gap-y-2 px-5 py-3 md:px-8">
            <div className="flex min-w-0 flex-1 items-center gap-2">
              <a
                href={to("/catalog")}
                data-action="back"
                aria-label={t.detail.back}
                title={t.detail.back}
                className={iconBtn}
              >
                <ArrowLeft size={16} aria-hidden="true" />
              </a>
              <span className="min-w-0 text-[14px] leading-[1.45] text-steel">{repoName}</span>
            </div>
            <div className="ml-auto flex shrink-0 items-center gap-2">
              {item.official.map((l, i) => (
                <OfficialButton
                  key={l.href}
                  link={l}
                  label={text.official[i]}
                  as="icon"
                  ariaLabel={officialAria(l.kind, text.official[i], t.detail)}
                  className="size-11 min-h-11 rounded-full"
                />
              ))}
              <a
                href={openHref}
                target="_blank"
                rel="noopener noreferrer"
                data-action="open-full"
                aria-label={t.detail.openFull}
                title={t.detail.openFull}
                className={iconBtn}
              >
                <Maximize size={16} aria-hidden="true" />
              </a>
              <a
                href={downloadHref}
                download={downloadName}
                data-action="download"
                aria-label={t.detail.download}
                title={t.detail.download}
                className={iconBtn}
              >
                <Download size={16} aria-hidden="true" />
              </a>
            </div>
          </div>
        </section>
        <div className="mx-auto flex min-h-0 w-full max-w-[1120px] flex-1 flex-col px-5 pb-5 md:px-8">
          <div className="relative min-h-[50vh] flex-1 overflow-hidden rounded-xl border-[1.5px] border-ink-2 bg-paper">
            <iframe
              title={t.detail.frameTitle.replace("{name}", item.name)}
              src={item.asset}
              lang="id"
              className="absolute inset-0 h-full w-full border-0 bg-paper"
              allow="clipboard-read; clipboard-write"
            />
          </div>
        </div>
      </main>
    </div>
  );
}
