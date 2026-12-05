import { createFileRoute } from "@tanstack/react-router";
import { dicts } from "@/i18n";
import { AliasPage } from "@/pages/Alias";

// Alias untuk /how-it-work. Ada juga aturan 301 di public/_redirects untuk Cloudflare.
export const Route = createFileRoute("/how-it-works")({
  head: () => ({
    meta: [
      { title: dicts.en.pages.aliasTitle },
      { httpEquiv: "refresh", content: "0;url=/how-it-work" },
    ],
    links: [{ rel: "canonical", href: "/how-it-work" }],
  }),
  component: AliasPage,
});
