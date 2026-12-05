import { useRouterState } from "@tanstack/react-router";
import { LOCALES, lp, stripLocale, useT, type Locale } from "@/i18n";

// Dua tautan biasa ke halaman yang sama di bahasa lain. Tanpa JS pun tetap jalan.
export function LanguageSwitcher() {
  const { locale, t } = useT();
  const pathname = useRouterState({ select: (st) => st.location.pathname });
  const base = stripLocale(pathname);
  const names: Record<Locale, string> = { en: t.ui.langEn, id: t.ui.langId };
  return (
    <nav aria-label={t.ui.language} data-lang-switch className="flex shrink-0 gap-0.5 rounded-4xl bg-surface p-0.5">
      {LOCALES.map((l) => (
        <a
          key={l}
          href={lp(l, base)}
          hrefLang={l}
          lang={l}
          aria-label={names[l]}
          aria-current={l === locale ? "true" : undefined}
          data-lang={l}
          className={`flex min-h-10 min-w-10 items-center justify-center rounded-4xl px-2.5 text-[14px] no-underline ${
            l === locale ? "border border-ink-2 bg-paper font-medium text-ink" : "border border-transparent text-steel hover:text-ink"
          }`}
        >
          {l.toUpperCase()}
        </a>
      ))}
    </nav>
  );
}
