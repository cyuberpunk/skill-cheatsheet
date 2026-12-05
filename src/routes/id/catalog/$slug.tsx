import { createFileRoute } from "@tanstack/react-router";
import { pageHead } from "@/i18n";
import { CatalogDetailPage, detailMeta, loadItem } from "@/pages/CatalogDetail";

export const Route = createFileRoute("/id/catalog/$slug")({
  loader: ({ params }) => loadItem(params.slug),
  head: ({ loaderData }) => {
    const m = loaderData ? detailMeta("id", loaderData.slug) : null;
    return m && loaderData ? pageHead("id", `/catalog/${loaderData.slug}`, m.title, m.description) : {};
  },
  component: Detail,
});

function Detail() {
  const { slug } = Route.useParams();
  return <CatalogDetailPage slug={slug} />;
}
