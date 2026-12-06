import { HeadContent, ScriptOnce, Scripts, createRootRoute, useRouterState } from "@tanstack/react-router";
import type { ReactNode } from "react";
import appCss from "../styles.css?url";
import { AsciiWave } from "@/components/site/AsciiWave";
import { NotFound } from "@/components/site/NotFound";
import { localeOfPath } from "@/i18n";
import { SITE_FONT_PRELOAD } from "@/data";
import { THEME_BOOTSTRAP } from "@/lib/theme";

// Judul dan deskripsi tiap halaman ditulis di route-nya lewat pageHead (src/i18n/index.ts).
// Nilai di bawah hanya cadangan untuk halaman tanpa head sendiri, yaitu 404.
const FALLBACK_TITLE = "skill-cheatsheet";

export const Route = createRootRoute({
  head: () => ({
    meta: [
      { charSet: "utf-8" },
      { name: "viewport", content: "width=device-width, initial-scale=1" },
      { title: FALLBACK_TITLE },
      { name: "theme-color", content: "#ffffff" },
    ],
    links: [
      { rel: "stylesheet", href: appCss },
      { rel: "icon", type: "image/svg+xml", href: "/favicon.svg" },
      SITE_FONT_PRELOAD,
    ],
  }),
  shellComponent: RootDocument,
  notFoundComponent: NotFound,
});

function RootDocument({ children }: { children: ReactNode }) {
  // 404.html dipakai Cloudflare untuk path apa pun yang tidak ada. Halaman itu murni statis:
  // tanpa script supaya tidak ada hidrasi yang tidak cocok dengan URL yang diminta.
  const pathname = useRouterState({ select: (st) => st.location.pathname });
  const isNotFoundPage = pathname === "/404";
  // Bahasa dokumen mengikuti awalan path: /id/... Indonesia, selain itu English.
  const lang = isNotFoundPage ? "en" : localeOfPath(pathname);
  return (
    <html lang={lang} suppressHydrationWarning>
      <head>
        <ScriptOnce>{THEME_BOOTSTRAP}</ScriptOnce>
        <HeadContent />
      </head>
      <body>
        <AsciiWave className="fixed inset-0 z-0" />
        <div className="relative z-10">{children}</div>
        {isNotFoundPage ? null : <Scripts />}
      </body>
    </html>
  );
}
