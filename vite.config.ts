import { copyFileSync, createReadStream, existsSync, mkdirSync, writeFileSync } from "node:fs";
import type { IncomingMessage, ServerResponse } from "node:http";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import type { Connect, Plugin, PreviewServer, ViteDevServer } from "vite";
import { defineConfig } from "vite-plus";
import { tanstackStart } from "@tanstack/react-start/plugin/vite";
import viteReact from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

const slugs = [
  "cursor-pstack",
  "addyosmani-agent-skills",
  "mattpocock-skills",
  "obra-superpowers",
  "emilkowalski-skills",
  "nutlope-hallmark",
  "pbakaus-impeccable",
  "miqdadbadjuber-anti-slop",
  "jakubkrehel-skills",
  "alchaincyf-nuwa-skill",
  "cyuberpunk-skill-cheatsheet",
  "cyuberpunk-inisiasi",
];

// English di akar, Indonesia di bawah /id. Semua halaman di-prerender.
const basePages = ["/", "/catalog", ...slugs.map((s) => `/catalog/${s}`), "/how-it-work", "/how-it-works"];
const localizedPages = [
  ...basePages,
  ...basePages.map((p) => (p === "/" ? "/id" : `/id${p}`)),
].map((path) => ({ path }));

const publicCheatsheets = fileURLToPath(new URL("./public/cheatsheets", import.meta.url));

function sourceFor(slug: string) {
  return join(publicCheatsheets, slug, "index.html");
}

function isSlug(value: string): boolean {
  return slugs.includes(value);
}

function serveCheatsheet(res: ServerResponse, slug: string, next: Connect.NextFunction) {
  const src = sourceFor(slug);
  if (!existsSync(src)) return next();
  res.statusCode = 200;
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  createReadStream(src).pipe(res);
}

function serveDownload(res: ServerResponse, slug: string, next: Connect.NextFunction) {
  const src = sourceFor(slug);
  if (!existsSync(src)) return next();
  res.statusCode = 200;
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  res.setHeader("Content-Disposition", `attachment; filename="${slug}-cheatsheet.html"`);
  createReadStream(src).pipe(res);
}

// Cloudflare Workers static assets (html_handling auto-trailing-slash) mengalihkan
// /cheatsheets/<slug>/index.html dan /cheatsheets/<slug>.html, jadi atribut download
// di tautan itu tidak jalan. Salinan di /cheatsheets/<slug>-download.html dilayani
// sebagai /cheatsheets/<slug>-download (200, tanpa alih). Nama berkas unduhan tetap <slug>-cheatsheet.html.
//
// Di vp dev / vp preview, Vite+TanStack malah mengalihkan /cheatsheets/<slug>/ ke
// /cheatsheets/<slug> (tanpa garis miring), lalu menampilkan 404 situs. Middleware ini
// dipasang di depan handler itu: tanpa garis miring di-307 ke bentuk ber-slash,
// bentuk ber-slash dan .../index.html dilayani 200.
const DOWNLOAD_RE = /^\/cheatsheets\/([^/]+)-download(?:\.html)?\/?$/;
const INDEX_RE = /^\/cheatsheets\/([^/]+)\/index\.html$/;
const SLASH_RE = /^\/cheatsheets\/([^/]+)\/$/;
const BARE_RE = /^\/cheatsheets\/([^/]+)$/;

function cheatsheetMiddleware(): Connect.NextHandleFunction {
  return (req: IncomingMessage, res: ServerResponse, next: Connect.NextFunction) => {
    const raw = req.url ?? "";
    const q = raw.indexOf("?");
    const path = q === -1 ? raw : raw.slice(0, q);
    const qs = q === -1 ? "" : raw.slice(q);

    const dl = path.match(DOWNLOAD_RE);
    if (dl && isSlug(dl[1])) return serveDownload(res, dl[1], next);

    const idx = path.match(INDEX_RE);
    if (idx && isSlug(idx[1])) return serveCheatsheet(res, idx[1], next);

    const slash = path.match(SLASH_RE);
    if (slash && isSlug(slash[1])) return serveCheatsheet(res, slash[1], next);

    const bare = path.match(BARE_RE);
    if (bare && isSlug(bare[1])) {
      res.statusCode = 307;
      res.setHeader("Location", `/cheatsheets/${bare[1]}/${qs}`);
      res.end();
      return;
    }

    next();
  };
}

// Pasang di depan stack (sesudah plugin lain merangkai middleware) supaya
// berjalan sebelum handler TanStack Start / Vite yang memakan path ini.
function prependMiddleware(server: ViteDevServer | PreviewServer) {
  return () => {
    server.middlewares.stack.unshift({
      route: "",
      handle: cheatsheetMiddleware(),
    });
  };
}

function cheatsheetAssets(): Plugin {
  return {
    name: "cheatsheet-assets",
    enforce: "pre",
    configureServer(server) {
      return prependMiddleware(server);
    },
    configurePreviewServer(server) {
      return prependMiddleware(server);
    },
    closeBundle() {
      const outDir = fileURLToPath(new URL("./dist/client", import.meta.url));
      const destDir = join(outDir, "cheatsheets");
      if (!existsSync(outDir)) return;
      mkdirSync(destDir, { recursive: true });
      const rules = slugs.flatMap((slug) => {
        const src = sourceFor(slug);
        if (!existsSync(src)) return [];
        copyFileSync(src, join(destDir, `${slug}-download.html`));
        return [
          `/cheatsheets/${slug}-download`,
          `  Content-Disposition: attachment; filename="${slug}-cheatsheet.html"`,
          "",
        ];
      });
      writeFileSync(join(outDir, "_headers"), rules.join("\n").trim() + "\n");
    },
  };
}

// Halaman statis: TanStack Start di-prerender saat build, hasilnya di dist/client.
// Tanpa Nitro dan tanpa @cloudflare/vite-plugin: tidak ada Worker, hanya static assets.
export default defineConfig({
  resolve: {
    alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) },
  },
  server: { port: 3000 },
  plugins: [
    cheatsheetAssets(),
    tanstackStart({
      prerender: {
        enabled: true,
        // crawlLinks dimatikan: halaman detail menaut ke /cheatsheets/<slug>/ (berkas statis,
        // bukan rute aplikasi). Semua rute marketing sudah tercantum di pages.
        crawlLinks: false,
        autoSubfolderIndex: false,
        failOnError: true,
      },
      pages: [
        ...localizedPages,
        { path: "/404" },
      ],
    }),
    viteReact(),
    tailwindcss(),
  ],
});
