// Data struktural yang sama untuk kedua bahasa. Teks yang dibaca orang ada di src/i18n/en.ts dan id.ts.
export const REPO_URL = "https://github.com/cyuberpunk/skill-cheatsheet";
export const NPX_CMD = "npx skills@latest add cyuberpunk/skill-cheatsheet";
export const PROMPT_REPO = "https://github.com/owner/repo";

// Rotating word in the hero headline. Each word is written in its own script, with a font matched to it (see .rw-* in styles.css).
export type WordFont = "latin" | "cyr" | "ja" | "ko" | "zh" | "hi" | "th";
export const HERO_WORDS: { text: string; lang: string; font: WordFont }[] = [
  { text: "Bahasa Indonesia", lang: "id", font: "latin" },
  { text: "English", lang: "en", font: "latin" },
  { text: "日本語", lang: "ja", font: "ja" },
  { text: "한국어", lang: "ko", font: "ko" },
  { text: "中文", lang: "zh-Hans", font: "zh" },
  { text: "Русский", lang: "ru", font: "cyr" },
  { text: "Español", lang: "es", font: "latin" },
  { text: "Français", lang: "fr", font: "latin" },
  { text: "हिन्दी", lang: "hi", font: "hi" },
  { text: "ไทย", lang: "th", font: "th" },
];
// Inclusive Sans (latin, main weight file) is preloaded on every page. The first hero word's script font is preloaded on the home routes only, so the first paint does not swap fonts.
export const SITE_FONT_PRELOAD = {
  rel: "preload",
  href: "/fonts/inclusive-sans-latin.woff2",
  as: "font",
  type: "font/woff2",
  crossOrigin: "anonymous",
} as const;
export const HERO_FONT_PRELOAD = {
  rel: "preload",
  href: "/fonts/mrs-saint-delafield.woff2",
  as: "font",
  type: "font/woff2",
  crossOrigin: "anonymous",
} as const;

export type NavKey = "home" | "catalog" | "how";
export const NAV: { href: string; key: NavKey }[] = [
  { href: "/", key: "home" },
  { href: "/catalog", key: "catalog" },
  { href: "/how-it-work", key: "how" },
];

export const STATS: { n: string; key: "skill" | "agent" | "hook" | "script" }[] = [
  { n: "1", key: "skill" },
  { n: "2", key: "agent" },
  { n: "1", key: "hook" },
  { n: "6", key: "script" },
];

export type Tone = "sun" | "sky" | "mint" | "rose" | "lilac";
export const TONE_BG: Record<Tone, string> = {
  sun: "bg-sun",
  sky: "bg-sky",
  mint: "bg-mint",
  rose: "bg-rose",
  lilac: "bg-lilac",
};

export type FlowId = "census" | "draft" | "build" | "verify" | "census2" | "diff" | "edit" | "build2" | "verify2";
export type FlowNode = { id: FlowId; code: string; tone: Tone };

export const FLOW_NEW: FlowNode[] = [
  { id: "census", code: "repo_census.py", tone: "sun" },
  { id: "draft", code: "draft_data.py", tone: "sky" },
  { id: "build", code: "build.py", tone: "mint" },
  { id: "verify", code: "verify.py + hex_check.py", tone: "rose" },
];

export const FLOW_UPDATE: FlowNode[] = [
  { id: "census2", code: "repo_census.py", tone: "sun" },
  { id: "diff", code: "census_diff.py", tone: "lilac" },
  { id: "edit", code: "", tone: "sky" },
  { id: "build2", code: "build.py", tone: "mint" },
  { id: "verify2", code: "verify.py + hex_check.py", tone: "rose" },
];

export type InsideId = "skill" | "reader" | "verifier" | "hook" | "scripts" | "template";
export const INSIDE: { id: InsideId; kind: "skill" | "agent" | "hook" | "script" | "template"; tone: Tone; tag: string }[] = [
  { id: "skill", kind: "skill", tone: "sun", tag: "SKILL.md" },
  { id: "reader", kind: "agent", tone: "sky", tag: "Read, Grep, Glob, Bash" },
  { id: "verifier", kind: "agent", tone: "mint", tag: "Read, Bash" },
  { id: "hook", kind: "hook", tone: "rose", tag: "Write|Edit" },
  { id: "scripts", kind: "script", tone: "lilac", tag: "scripts/" },
  { id: "template", kind: "template", tone: "sun", tag: "assets/template" },
];

export type GateId = "js" | "overflow" | "colors" | "cards" | "scroll" | "interactions" | "banned" | "todo";
export const GATE_IDS: GateId[] = ["js", "overflow", "colors", "cards", "scroll", "interactions", "banned", "todo"];

export type PaletteId = "yellow" | "blue" | "green" | "pink" | "purple" | "white" | "gray" | "text" | "dark" | "muted";
export const PALETTE: { id: PaletteId; hex: string }[] = [
  { id: "yellow", hex: "#FFE8A3" },
  { id: "blue", hex: "#BCDCF7" },
  { id: "green", hex: "#C3EBD2" },
  { id: "pink", hex: "#F8CBDC" },
  { id: "purple", hex: "#DCD1F6" },
  { id: "white", hex: "#FFFFFF" },
  { id: "gray", hex: "#F3F3F3" },
  { id: "text", hex: "#0D0D0D" },
  { id: "dark", hex: "#0D0E10" },
  { id: "muted", hex: "#646F79" },
];

export type InstallKey = "plugin" | "npx" | "manual";
export const INSTALL_KEYS: InstallKey[] = ["plugin", "npx", "manual"];
export const INSTALL_CMDS: Record<InstallKey, string[]> = {
  plugin: ["/plugin marketplace add cyuberpunk/skill-cheatsheet", "/plugin install skill-cheatsheet@skill-cheatsheet"],
  npx: [NPX_CMD],
  manual: [
    "git clone https://github.com/cyuberpunk/skill-cheatsheet",
    "cp -r skill-cheatsheet/plugin/skill-cheatsheet/skills/skill-cheatsheet ~/.claude/skills/",
  ],
};
