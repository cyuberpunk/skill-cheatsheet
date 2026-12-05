import { useRouterState } from "@tanstack/react-router";
import { LanguageSwitcher } from "@/components/site/LanguageSwitcher";
import { ThemeToggle } from "@/components/site/ThemeToggle";
import { RepoButton } from "@/components/site/GitHub";
import { NAV } from "@/data";
import { stripLocale, useT } from "@/i18n";

export function Brand() {
  return (
    <span className="flex items-center gap-2.5">
      <span className="flex h-5 gap-[3px]" aria-hidden="true">
        {["bg-sun", "bg-sky", "bg-mint", "bg-rose", "bg-lilac"].map((c) => (
          <i key={c} className={`block w-1.5 rounded-xs border border-ink-2 ${c}`} />
        ))}
      </span>
      <b className="text-[17px] font-semibold tracking-[-0.01em]">skill-cheatsheet</b>
    </span>
  );
}

function isActive(pathname: string, href: string) {
  const p = stripLocale(pathname);
  if (href === "/") return p === "/";
  return p === href || p.startsWith(href + "/");
}

export function Header() {
  const { t, to } = useT();
  const pathname = useRouterState({ select: (st) => st.location.pathname });
  return (
    <header className="sticky top-0 z-30 border-b border-surface bg-paper">
      <div className="mx-auto flex h-16 max-w-[1120px] items-center gap-2 px-4 sm:gap-3 sm:px-5 md:gap-4 md:px-8">
        <a href={to("/")} aria-label={t.ui.homeAria} className="shrink-0 no-underline">
          <Brand />
        </a>
        <nav aria-label={t.ui.navMain} className="hidden flex-1 items-center gap-1 sm:flex">
          {NAV.map((n) => (
            <a
              key={n.href}
              href={to(n.href)}
              aria-current={isActive(pathname, n.href) ? "page" : undefined}
              className={`rounded-4xl px-3 py-2 no-underline ${
                isActive(pathname, n.href) ? "bg-surface font-medium text-ink" : "text-ink hover:bg-surface"
              }`}
            >
              {t.nav[n.key]}
            </a>
          ))}
        </nav>
        <div className="ml-auto flex items-center gap-1.5 sm:gap-2 md:gap-3">
          <LanguageSwitcher />
          <ThemeToggle />
          <RepoButton size="sm" iconOnlyOnMobile className="max-sm:size-10 max-sm:min-h-10 max-sm:px-0" />
        </div>
      </div>
      <nav aria-label={t.ui.navMobile} className="overflow-x-auto border-t border-surface sm:hidden">
        <div className="flex gap-1 px-5 py-2">
          {NAV.map((n) => (
            <a
              key={n.href}
              href={to(n.href)}
              aria-current={isActive(pathname, n.href) ? "page" : undefined}
              className={`shrink-0 rounded-4xl px-3 py-1.5 no-underline ${
                isActive(pathname, n.href) ? "bg-surface font-medium text-ink" : "text-ink hover:bg-surface"
              }`}
            >
              {t.nav[n.key]}
            </a>
          ))}
        </div>
      </nav>
    </header>
  );
}
