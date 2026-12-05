import type { CatalogSlug } from "@/catalog";
import type { FlowId, GateId, InsideId, InstallKey, NavKey, PaletteId } from "@/data";

// Kamus bahasa Inggris (bahasa default). Kamus Indonesia di id.ts memakai tipe yang sama,
// jadi kunci yang kurang atau berlebih gagal saat typecheck.
// Tag sederhana di dalam string: <m>..</m> stabilo, <m2>..<m5>, <b>, <u>, <c> kode (lihat rich.tsx).

type CatalogText = { countLabel: string; builtFrom: string; blurb: string; official: string[] };

export const en = {
  htmlLang: "en",
  ui: {
    skip: "Skip to content",
    homeAria: "skill-cheatsheet, go to home",
    navMain: "Main navigation",
    navMobile: "Main navigation (mobile)",
    language: "Language",
    langEn: "English",
    langId: "Bahasa Indonesia",
    github: "GitHub",
    copy: "Copy",
    copied: "Copied",
    copiedStatus: "Command copied",
    themeToggle: "Switch between light and dark mode",
    themeToLight: "Switch to light mode",
    themeToDark: "Switch to dark mode",
  },
  nav: { home: "Home", catalog: "Catalog", how: "How it works" } satisfies Record<NavKey, string>,
  pages: {
    home: {
      title: "skill-cheatsheet: turn a skill repo into an interactive cheatsheet",
      description:
        "A plugin for coding agents. Give it a skill repo URL and get one offline index.html tested in a browser: a card per skill, diagrams, a task picker, and scenarios.",
    },
    catalog: {
      title: "Cheatsheet catalog | skill-cheatsheet",
      description:
        "Five interactive cheatsheets built from public skill repos, plus a Meta section for the skill-cheatsheet plugin and inisiasi.",
    },
    how: {
      title: "How it works | skill-cheatsheet",
      description:
        "The skill-cheatsheet flow: census, draft data, build, verify, plus update mode with census_diff, two agents, and a PostToolUse hook.",
    },
    aliasTitle: "How it works | skill-cheatsheet",
    detailTitle: "{name} cheatsheet | skill-cheatsheet",
    detailDescription: "Unofficial cheatsheet for {repo}. {count}, built from {from}. The cheatsheet content is in Indonesian.",
  },
  hero: {
    badge: "Plugin for coding agents. MIT license.",
    title: "Turn a skill repo into an <m>interactive cheatsheet</m>",
    titleIn: "in",
    titleFull: "Turn a skill repo into an interactive cheatsheet in your language.",
    lead:
      "Give your coding agent one skill repo URL. It scans the repo, builds <b>one index.html</b> that works offline, and <u>tests it in a browser</u> before it says it is done.",
    install: "Install the skill",
    installLabel: "Install with npx skills",
    note:
      "Needs <c>python3</c> and <c>git</c>. The verify step also needs <m4>Playwright and system Chrome</m4>.",
    statsCaption: "Plugin contents, from the kit's census.",
    stats: { skill: "skill", agent: "agents", hook: "PostToolUse hook", script: "Python scripts" },
  },
  how: {
    eyebrow: "How it works",
    title: "Four steps, <u>each with its own script</u>",
    teaserLead:
      "Census, draft data, build, then verify in a browser. When the repo changes, the same path runs again through census_diff.",
    teaserLink: "See the full flow",
    lead:
      "Click a box to see what that step does and what comes out of it. The second tab shows how to update a cheatsheet that already exists.",
    modeLabel: "Mode",
    tabNew: "Build new",
    tabUpdate: "Update mode",
    flowNewLabel: "Build flow",
    flowUpdateLabel: "Update flow",
    output: "Output",
    manualEdit: "manual edit",
    agentsEyebrow: "Agents and hook",
    agentsTitle: "The one that writes is kept apart from <m2>the one that judges</m2>",
    agentsLead:
      "The skill holds the six-step recipe. The two agents and the hook come along only when you install it as a Claude Code plugin.",
    flow: {
      census: {
        label: "Census",
        text: "Scans the repo: lists every SKILL.md, its frontmatter, commands, agents, hooks, manifests, and the install lines in the README. The card count comes from the folders, not from what the README claims.",
        out: "census.json",
      },
      draft: {
        label: "Draft data",
        text: "Fills in data from the census: name, description quote, counts, version, commit, date (WIB), license, and a proposed mix of the five colors. Everything else gets a TODO-TEXT marker for the agent to write, in the language you chose, after reading each SKILL.md.",
        out: "draft data + TODO-TEXT markers",
      },
      build: {
        label: "Build",
        text: "Joins the template parts and the data into one index.html that works offline.",
        out: "index.html",
      },
      verify: {
        label: "Verify",
        text: "Opens the page in system Chrome at 1280x800 and 390x844 and runs every quality gate. After it passes, the viewport screenshots get checked by eye.",
        out: "PASS or FAIL with numbers",
      },
      census2: {
        label: "New census",
        text: "Rescans the repo into a new census. The old census stays as the baseline.",
        out: "new census.json",
      },
      diff: {
        label: "Diff",
        text: "Compares the old and new census. Exit code: 0 no change, 1 changes found, 2 error.",
        out: "list of skills added, removed, renamed, or changed",
      },
      edit: {
        label: "Patch data",
        text: "Patches only what the diff names: cards, cheat rows, scenario references, counts, install lines, version, commit, and date.",
        out: "updated draft data",
      },
      build2: {
        label: "Build",
        text: "Rebuilds index.html from the updated data.",
        out: "index.html",
      },
      verify2: {
        label: "Verify",
        text: "Runs again with the new card count. The quality gates are the same as for the first build.",
        out: "PASS or FAIL with numbers",
      },
    } satisfies Record<FlowId, { label: string; text: string; out: string }>,
  },
  inside: {
    eyebrow: "What's inside",
    title: "One skill, two agents, <m2>one hook</m2>, six scripts",
    lead:
      "The skill holds the recipe. The agents split reading from verifying, so the one that judges is not the one that wrote.",
    note:
      "Agents and the hook come along only when you install it as a Claude Code plugin. With <c>npx skills</c> or a manual copy you get the skill and the scripts.",
    kinds: { skill: "Skill", agent: "Agent", hook: "Hook", script: "Scripts", template: "Template" },
    items: {
      skill: {
        name: "skill-cheatsheet",
        text: "A six-step recipe: census, read, draft, build, verify, look. It runs when you give it a skill repo URL or path.",
      },
      reader: {
        name: "repo-reader",
        text: "Shallow-clones the repo when given a URL, runs the census, and writes facts.md. It does not write the page. In update mode it runs census_diff.",
      },
      verifier: {
        name: "cheatsheet-verifier",
        text: "Runs verify.py and hex_check.py, looks at the screenshots, and reports PASS or FAIL with numbers. It does not edit, and it may not loosen the gates.",
      },
      hook: {
        name: "PostToolUse",
        text: "After a Write or Edit, runs hex_check.py with a 15 second limit. It only warns (colors outside the list, scroll into view, backdrop filter, em and en dashes) and never blocks.",
      },
      scripts: {
        name: "6 Python scripts",
        text: "repo_census, draft_data, census_diff, build, verify, hex_check. Run them with python3.",
      },
      template: {
        name: "7-part template",
        text: "A page skeleton in seven parts that build.py assembles, plus AGENTS.md and DESIGN.md as references for the design rules.",
      },
    } satisfies Record<InsideId, { name: string; text: string }>,
  },
  quality: {
    eyebrow: "Quality bar",
    title: "A page is done when <u>every gate passes</u>",
    lead: "verify.py exits with 0 on pass and 1 on fail. It never edits the page.",
    gates: {
      js: { k: "0", t: "JavaScript errors", d: "Zero errors at 1280x800 and 390x844, including after every interaction is tested." },
      overflow: { k: "0", t: "Horizontal overflow", d: "overflowX equals 0, also after the page is scrolled." },
      colors: { k: "10", t: "Allowed colors", d: "Only the 5 pastels and 5 neutrals. Any other hex fails the check." },
      cards: { k: "=", t: "Cards equal skills", d: "The number of cards on the page must equal the skill count from the census." },
      scroll: { k: "18.5", t: "ms median scroll limit", d: "The median frame time while scrolling must stay under this limit. The target is about 16.7 ms." },
      interactions: { k: "10+", t: "Interactions tested", d: "Diagram detail, search, chips, open cards, expand and collapse all, task picker, scenario stepper, copy button, cheat rows, and arrow keys in the install tabs." },
      banned: { k: "3", t: "Banned patterns", d: "No scroll into view, backdrop filter, or content-visibility on sections. The hook also warns about em and en dashes." },
      todo: { k: "0", t: "Leftover TODO-TEXT", d: "Verify fails while any TODO-TEXT marker or draft placeholder remains." },
    } satisfies Record<GateId, { k: string; t: string; d: string }>,
    paletteTitle: "Ten colors, no more",
    paletteHint: "Hover or focus a swatch to see its name and hex.",
    palette: {
      yellow: "Yellow pastel",
      blue: "Blue pastel",
      green: "Green pastel",
      pink: "Pink pastel",
      purple: "Purple pastel",
      white: "White",
      gray: "Light gray",
      text: "Primary text",
      dark: "Dark text and lines",
      muted: "Secondary text",
    } satisfies Record<PaletteId, string>,
  },
  install: {
    eyebrow: "Install",
    title: "Install three ways, then <m5>ask in one sentence</m5>",
    lead:
      "Pick one. The Claude Code plugin is the only route that also brings the two agents and the hook.",
    tabsLabel: "Ways to install",
    methods: {
      plugin: {
        title: "Claude Code plugin",
        steps: ["Add the marketplace", "Install the plugin"],
        note: "The only route that also brings the 2 agents and the PostToolUse hook.",
      },
      npx: {
        title: "npx skills",
        steps: ["Install the skill"],
        note: "Brings the skill and the scripts. The agents and the hook do not come along.",
      },
      manual: {
        title: "Manual copy",
        steps: ["Clone the repo", "Copy the skill folder"],
        note: "For Cursor or Codex, copy into .cursor/skills/ or ~/.codex/skills/. Run the scripts with python3 and do not rely on the exec bit.",
      },
    } satisfies Record<InstallKey, { title: string; steps: string[]; note: string }>,
    askTitle: "Then ask your agent",
    prompt: "Make a cheatsheet for {url}",
    askText: "Replace the URL with the skill repo you want. You get a <c><repo>-cheatsheet/</c> folder with an <b>index.html</b> inside.",
    askNeeds: "Needs <c>python3</c> and <c>git</c>. The verify step needs Playwright and system Chrome.",
  },
  catalogTeaser: {
    eyebrow: "Catalog",
    title: "Five cheatsheets <m3>already built</m3>",
    lead:
      "These are local builds from each owner's public repo, not the owners' own sites. The catalog lists them all and opens each cheatsheet.",
    metaNote: "The catalog also has a Meta section for {names}.",
    and: " and ",
    open: "Open the catalog",
  },
  catalog: {
    eyebrow: "Catalog",
    title: "Five cheatsheets from <m3>public repos</m3>",
    lead:
      "Every page here is a local build from the skill-cheatsheet kit. None is an official site of the repo owner. The owner's GitHub or homepage is linked on each card and on each cheatsheet page. The cheatsheet content itself is in Indonesian.",
    metaEyebrow: "Meta",
    metaTitle: "About cyuberpunk's <m>plugins and tools</m>",
    metaLead:
      "Kept apart from the five above, because these are cheatsheets for the skill-cheatsheet plugin and for inisiasi, not for other people's skill bundles.",
    openCheatsheet: "Open cheatsheet",
    shotAlt: "Screenshot of the {name} cheatsheet: top of the page",
  },
  detail: {
    sectionLabel: "Official sources and notes",
    crumb: "Catalog",
    unofficial: "This is <b>not an official page</b> of {repo}. It is a community cheatsheet built locally from their public source.",
    language: "The cheatsheet below is written in Indonesian.",
    official: "Official sources:",
    frameTitle: "{name} cheatsheet",
    openFull: "Open full screen",
    download: "Download index.html",
  },
  alias: {
    title: "This page moved",
    before: "The correct address is",
    after: ".",
  },
  notFound: {
    title: "This page <m4>does not exist</m4>.",
    text: "The address may have a typo, or the page was never made.",
    home: "Back to home",
  },
  footer: {
    about: "A plugin that builds interactive cheatsheets from skill repos. MIT license, copyright 2026 yara.",
    code: "Source: {link}.",
    built: "Built with Vite+, TanStack Start (static prerender), Tailwind v4, and shadcn/ui on Base UI.",
  },
  faq: {
    eyebrow: "FAQ",
    title: "Common <m4>questions</m4>",
    items: [
      { q: "What does it produce?", a: "One index.html that works offline: a card per skill, diagrams, a task picker, scenarios, and cheat tables. It is written in the language you ask for." },
      { q: "Which languages can it write?", a: "Any. Name one in your request (for example \"in Japanese\"). If you do not, it uses the language you write in, and falls back to English. English and Indonesian ship ready; for any other language the agent translates the interface table first, then writes every card in that language. Command names and code are never translated." },
      { q: "What do I need installed?", a: "python3 and git. The verify step also needs Playwright and system Chrome (pip install playwright). Without them the page still builds, but the quality gates cannot run." },
      { q: "Where is the source?", a: "github.com/cyuberpunk/skill-cheatsheet, under the MIT license. The repo holds the plugin and the code of this site." },
      { q: "Was the plugin checked with claude plugin validate?", a: "Yes. The command passes for the plugin and for the marketplace manifest (Claude Code 2.1.332). It only warns that no icon is set. The kit's build and verify scripts also ran on the five example repos above." },
      { q: "What if the repo I read changes?", a: "Use update mode. census_diff compares the old and new census, and only the parts that changed get edited. Exit code 0 means no change, 1 means a change, 2 means an error." },
      { q: "Are the example pages the owners' official sites?", a: "No. They are local builds from this kit, made from each owner's public repo and shown here only as sample output. Each detail page links to the official source." },
      { q: "What license is it under?", a: "MIT. Copyright 2026 yara." },
    ],
  },
  catalogItems: {
    "cursor-pstack": {
      countLabel: "59 skills",
      builtFrom: "v0.15.50, MIT, Lauren Tan. The commit is not recorded in the finished cheatsheet.",
      blurb:
        "The pstack plugin that lives in the cursor/plugins repo. This cheatsheet was built from the pstack folder there, not from poteto/pstack (that address returns 404).",
      official: ["GitHub (cursor/plugins, pstack folder)"],
    },
    "addyosmani-agent-skills": {
      countLabel: "26 skills",
      builtFrom: "plugin v0.6.19, commit 57d90c8, MIT",
      blurb: "Also ships 10 commands, 5 agents, and 7 hook files. Built from the public addyosmani/agent-skills repo.",
      official: ["GitHub (addyosmani/agent-skills)"],
    },
    "mattpocock-skills": {
      countLabel: "40 skills",
      builtFrom: "plugin v1.3.2, commit 58af1d7, MIT",
      blurb: "27 official, 9 beta, 4 other. Built from the public mattpocock/skills repo.",
      official: ["GitHub (mattpocock/skills)", "AI Hero newsletter (README link)"],
    },
    "obra-superpowers": {
      countLabel: "15 skills",
      builtFrom: "v7.0.2, commit 22f0b46, MIT",
      blurb: "Install tabs for 16 platforms. Built from the public obra/superpowers repo.",
      official: ["GitHub (obra/superpowers)"],
    },
    "emilkowalski-skills": {
      countLabel: "21 skills",
      builtFrom: "no release tags, commit f2a50de, 2 Dec 2026, MIT",
      blurb: "5 of them can only be called by the user. Built from the public emilkowalski/skills repo.",
      official: ["GitHub (emilkowalski/skills)", "Official homepage (aiforui.dev/skills)"],
    },
    "cyuberpunk-skill-cheatsheet": {
      countLabel: "1 skill",
      builtFrom: "plugin v0.1.0, no release tag, MIT",
      blurb:
        "A page about this plugin itself: 1 skill, 2 agents, 1 hook, and 6 scripts. The source is the GitHub repo that also holds this site.",
      official: ["GitHub (cyuberpunk/skill-cheatsheet)"],
    },
    "cyuberpunk-inisiasi": {
      countLabel: "12 cards (2 skills, 10 MCP tools)",
      builtFrom:
        "mcp/package.json 0.1.1, no release tags, commit 097d58f, 29 Nov 2026, GPL-3.0-or-later. Published npm package: 0.1.0",
      blurb:
        "A hybrid of 2 skills (inisiasi, selera) and a local MCP server with 10 tools. The 439-skill catalog and 56 SoT files are data the tools read, not skills the repo ships. License GPL-3.0-or-later.",
      official: ["GitHub (cyuberpunk/inisiasi)", "inisiasi package on npm"],
    },
  } satisfies Record<CatalogSlug, CatalogText>,
};

export type Dict = typeof en;
