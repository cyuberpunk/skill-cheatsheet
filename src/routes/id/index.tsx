import { createFileRoute } from "@tanstack/react-router";
import { dicts, pageHead } from "@/i18n";
import { HomePage } from "@/pages/Home";

export const Route = createFileRoute("/id/")({
  head: () => pageHead("id", "/", dicts.id.pages.home.title, dicts.id.pages.home.description),
  component: HomePage,
});
