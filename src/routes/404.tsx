import { createFileRoute } from "@tanstack/react-router";
import { NotFound } from "@/components/site/NotFound";

// Rute nyata supaya prerender menghasilkan 404.html (Cloudflare memakainya untuk path yang tidak ada).
export const Route = createFileRoute("/404")({
  component: NotFound,
});
