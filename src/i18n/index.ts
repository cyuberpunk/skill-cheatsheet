import { useRouterState } from "@tanstack/react-router";
import { en, type Dict } from "@/i18n/en";
import { id } from "@/i18n/id";

export type Locale = "en" | "id";
export const LOCALES: Locale[] = ["en", "id"];
export const dicts: Record<Locale, Dict> = { en, id };

// Origin produksi. hreflang, canonical, dan og:url memakai URL absolut dari sini.
export const SITE_ORIGIN = "https://cheatsheet.cyuber.work";

function trim(p: string) {
  return p.length > 1 && p.endsWith("/") ? p.slice(0, -1) : p;
}

export function localeOfPath(pathname: string): Locale {
  const p = trim(pathname);
  return p === "/id" || p.startsWith("/id/") ? "id" : "en";
}

// "/id/catalog/x" -> "/catalog/x", "/id" -> "/"
export function stripLocale(pathname: string): string {
  const p = trim(pathname);
  if (p === "/id") return "/";
  if (p.startsWith("/id/")) return p.slice(3);
  return p;
}

// Path tanpa awalan bahasa -> path untuk bahasa tertentu. "/" di ID menjadi "/id".
export function lp(locale: Locale, path: string): string {
  if (locale === "en") return path;
  return path === "/" ? "/id" : `/id${path}`;
}

export function useLocale(): Locale {
  return useRouterState({ select: (st) => localeOfPath(st.location.pathname) });
}

export function useT() {
  const locale = useLocale();
  return { locale, t: dicts[locale], to: (path: string) => lp(locale, path) };
}

// <title>, deskripsi, Open Graph, dan hreflang untuk satu halaman.
export function pageHead(locale: Locale, basePath: string, title: string, description: string) {
  const alt = (l: Locale) => SITE_ORIGIN + lp(l, basePath);
  const self = alt(locale);
  return {
    meta: [
      { title },
      { name: "description", content: description },
      { property: "og:title", content: title },
      { property: "og:description", content: description },
      { property: "og:type", content: "website" },
      { property: "og:locale", content: locale === "en" ? "en_US" : "id_ID" },
      { property: "og:locale:alternate", content: locale === "en" ? "id_ID" : "en_US" },
      { property: "og:site_name", content: "skill-cheatsheet" },
      { property: "og:url", content: self },
      { property: "og:image", content: `${SITE_ORIGIN}/og.png` },
      { property: "og:image:width", content: "1200" },
      { property: "og:image:height", content: "630" },
      { property: "og:image:alt", content: "skill-cheatsheet: turn a skill repo into an interactive cheatsheet" },
      { name: "twitter:card", content: "summary_large_image" },
      { name: "twitter:title", content: title },
      { name: "twitter:description", content: description },
      { name: "twitter:image", content: `${SITE_ORIGIN}/og.png` },
    ],
    links: [
      { rel: "canonical", href: self },
      { rel: "alternate", hrefLang: "en", href: alt("en") },
      { rel: "alternate", hrefLang: "id", href: alt("id") },
      { rel: "alternate", hrefLang: "x-default", href: alt("en") },
    ],
  };
}
