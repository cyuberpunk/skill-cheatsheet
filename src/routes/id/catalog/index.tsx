import { createFileRoute } from "@tanstack/react-router";
import { dicts, pageHead } from "@/i18n";
import { CatalogIndexPage } from "@/pages/CatalogIndex";

export const Route = createFileRoute("/id/catalog/")({
  head: () => pageHead("id", "/catalog", dicts.id.pages.catalog.title, dicts.id.pages.catalog.description),
  component: CatalogIndexPage,
});
