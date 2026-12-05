import type { Tone } from "@/data";

export type CatalogSlug =
  | "cursor-pstack"
  | "addyosmani-agent-skills"
  | "mattpocock-skills"
  | "obra-superpowers"
  | "emilkowalski-skills"
  | "cyuberpunk-skill-cheatsheet"
  | "cyuberpunk-inisiasi";

export type OfficialLink = {
  href: string;
  kind: "github" | "home" | "bulletin" | "npm";
};

export type CatalogItem = {
  slug: CatalogSlug;
  group: "cheatsheet" | "meta";
  owner: string;
  repo: string;
  name: string;
  count: number;
  tone: Tone;
  official: OfficialLink[];
  asset: string;
  shot: string;
};

// Satu sumber data struktural untuk /catalog dan /catalog/<slug>, dipakai kedua bahasa.
// Teks (jumlah, asal versi, blurb, label tautan) ada di kamus: src/i18n/en.ts dan id.ts.
// Isi: 5 cheatsheet yang sudah dibuat. Entri meta dipisah, bukan bagian dari 5 itu.
export const CATALOG: CatalogItem[] = [
  {
    slug: "cursor-pstack",
    group: "cheatsheet",
    owner: "cursor",
    repo: "plugins/pstack",
    name: "pstack",
    count: 59,
    tone: "sun",
    official: [{ href: "https://github.com/cursor/plugins/tree/main/pstack", kind: "github" }],
    asset: "/cheatsheets/cursor-pstack/",
    shot: "/shots/pstack.webp",
  },
  {
    slug: "addyosmani-agent-skills",
    group: "cheatsheet",
    owner: "addyosmani",
    repo: "agent-skills",
    name: "agent-skills",
    count: 26,
    tone: "sky",
    official: [{ href: "https://github.com/addyosmani/agent-skills", kind: "github" }],
    asset: "/cheatsheets/addyosmani-agent-skills/",
    shot: "/shots/agent-skills.webp",
  },
  {
    slug: "mattpocock-skills",
    group: "cheatsheet",
    owner: "mattpocock",
    repo: "skills",
    name: "mattpocock-skills",
    count: 40,
    tone: "mint",
    official: [
      { href: "https://github.com/mattpocock/skills", kind: "github" },
      { href: "https://www.aihero.dev/s/skills-newsletter", kind: "bulletin" },
    ],
    asset: "/cheatsheets/mattpocock-skills/",
    shot: "/shots/mattpocock-skills.webp",
  },
  {
    slug: "obra-superpowers",
    group: "cheatsheet",
    owner: "obra",
    repo: "superpowers",
    name: "superpowers",
    count: 15,
    tone: "rose",
    official: [{ href: "https://github.com/obra/superpowers", kind: "github" }],
    asset: "/cheatsheets/obra-superpowers/",
    shot: "/shots/superpowers.webp",
  },
  {
    slug: "emilkowalski-skills",
    group: "cheatsheet",
    owner: "emilkowalski",
    repo: "skills",
    name: "emilkowalski-skills",
    count: 21,
    tone: "lilac",
    official: [
      { href: "https://github.com/emilkowalski/skills", kind: "github" },
      { href: "https://aiforui.dev/skills", kind: "home" },
    ],
    asset: "/cheatsheets/emilkowalski-skills/",
    shot: "/shots/emilkowalski-skills.webp",
  },
  {
    slug: "cyuberpunk-skill-cheatsheet",
    group: "meta",
    owner: "cyuberpunk",
    repo: "skill-cheatsheet",
    name: "skill-cheatsheet",
    count: 1,
    tone: "sun",
    official: [{ href: "https://github.com/cyuberpunk/skill-cheatsheet", kind: "github" }],
    asset: "/cheatsheets/cyuberpunk-skill-cheatsheet/",
    shot: "/shots/skill-cheatsheet.webp",
  },
  {
    slug: "cyuberpunk-inisiasi",
    group: "meta",
    owner: "cyuberpunk",
    repo: "inisiasi",
    name: "inisiasi",
    count: 12,
    tone: "mint",
    official: [
      { href: "https://github.com/cyuberpunk/inisiasi", kind: "github" },
      { href: "https://www.npmjs.com/package/inisiasi", kind: "npm" },
    ],
    asset: "/cheatsheets/cyuberpunk-inisiasi/",
    shot: "/shots/inisiasi.webp",
  },
];

export const CATALOG_MAIN = CATALOG.filter((x) => x.group === "cheatsheet");
export const CATALOG_META = CATALOG.filter((x) => x.group === "meta");

export function catalogBySlug(slug: string) {
  return CATALOG.find((x) => x.slug === slug);
}

export const CATALOG_PATHS = CATALOG.map((x) => `/catalog/${x.slug}`);
