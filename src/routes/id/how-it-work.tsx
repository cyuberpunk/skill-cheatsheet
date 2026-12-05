import { createFileRoute } from "@tanstack/react-router";
import { dicts, pageHead } from "@/i18n";
import { HowItWorkPage } from "@/pages/HowItWork";

export const Route = createFileRoute("/id/how-it-work")({
  head: () => pageHead("id", "/how-it-work", dicts.id.pages.how.title, dicts.id.pages.how.description),
  component: HowItWorkPage,
});
