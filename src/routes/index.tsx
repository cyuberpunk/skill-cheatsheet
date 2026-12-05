import { createFileRoute } from "@tanstack/react-router";
import { HERO_FONT_PRELOAD } from "@/data";
import { dicts, pageHead } from "@/i18n";
import { HomePage } from "@/pages/Home";

export const Route = createFileRoute("/")({
  head: () => {
    const h = pageHead("en", "/", dicts.en.pages.home.title, dicts.en.pages.home.description);
    return { ...h, links: [...h.links, HERO_FONT_PRELOAD] };
  },
  component: HomePage,
});
