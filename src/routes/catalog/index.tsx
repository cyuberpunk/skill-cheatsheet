import { createFileRoute } from "@tanstack/react-router";
import { dicts, pageHead } from "@/i18n";
import { CatalogIndexPage } from "@/pages/CatalogIndex";

export const Route = createFileRoute("/catalog/")({
  head: () => pageHead("en", "/catalog", dicts.en.pages.catalog.title, dicts.en.pages.catalog.description),
  component: CatalogIndexPage,
});
