import { createFileRoute } from "@tanstack/react-router";
import { dicts, pageHead } from "@/i18n";
import { HowItWorkPage } from "@/pages/HowItWork";

export const Route = createFileRoute("/how-it-work")({
  head: () => pageHead("en", "/how-it-work", dicts.en.pages.how.title, dicts.en.pages.how.description),
  component: HowItWorkPage,
});
