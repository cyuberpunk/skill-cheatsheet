import { createFileRoute } from "@tanstack/react-router";
import { dicts, pageHead } from "@/i18n";
import { HomePage } from "@/pages/Home";

export const Route = createFileRoute("/")({
  head: () => pageHead("en", "/", dicts.en.pages.home.title, dicts.en.pages.home.description),
  component: HomePage,
});
