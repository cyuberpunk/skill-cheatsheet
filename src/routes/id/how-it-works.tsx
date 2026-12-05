import { createFileRoute } from "@tanstack/react-router";
import { dicts } from "@/i18n";
import { AliasPage } from "@/pages/Alias";

// Alias untuk /id/how-it-work. Ada juga aturan 301 di public/_redirects untuk Cloudflare.
export const Route = createFileRoute("/id/how-it-works")({
  head: () => ({
    meta: [
      { title: dicts.id.pages.aliasTitle },
      { httpEquiv: "refresh", content: "0;url=/id/how-it-work" },
    ],
    links: [{ rel: "canonical", href: "/id/how-it-work" }],
  }),
  component: AliasPage,
});
