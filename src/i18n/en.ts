import type { CatalogSlug } from "@/catalog";
import type { FlowId, GateId, InsideId, InstallKey, NavKey } from "@/data";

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
        "Nine interactive cheatsheets built from public skill repos, plus a Meta section for the skill-cheatsheet plugin and inisiasi.",
    },
    how: {
      title: "How it works | skill-cheatsheet",
      description:
        "The skill-cheatsheet flow: census, draft data, build, verify, plus update mode with census_diff, two agents, and a PostToolUse hook.",
    },
    aliasTitle: "How it works | skill-cheatsheet",
    detailTitle: "{name} cheatsheet | skill-cheatsheet",
    detailDescription: "Unofficial cheatsheet for {repo}. {count}, built from {from}. The cheatsheet is in English and Indonesian.",
  },
  hero: {
    title: "Turn a skill repo into an <m>interactive cheatsheet</m>",
    titleIn: "in",
    titleFull: "Turn a skill repo into an interactive cheatsheet in your language.",
    lead:
      "Give your agent a skill repo URL. It reads the repo, writes <b>one index.html</b> that works offline, and <u>checks that page in a browser</u>.",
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
        brief: "Lists every skill, command, agent, and hook.",
        text: "Scans the repo: lists every SKILL.md, its frontmatter, commands, agents, hooks, manifests, and the install lines in the README. The card count comes from the folders, not from what the README claims.",
        out: "census.json",
      },
      draft: {
        label: "Draft data",
        brief: "Fills what the census found and marks the rest for the agent.",
        text: "Fills in data from the census: name, description quote, counts, version, commit, date (WIB), license, and a proposed mix of the five colors. Everything else gets a TODO-TEXT marker for the agent to write, in the language you chose, after reading each SKILL.md.",
        out: "draft data + TODO-TEXT markers",
      },
      build: {
        label: "Build",
        brief: "Joins the template and data into one offline page.",
        text: "Joins the template parts and the data into one index.html that works offline.",
        out: "index.html",
      },
      verify: {
        label: "Verify",
        brief: "Opens the page in Chrome and runs every quality gate.",
        text: "Opens the page in system Chrome at 1280x800 and 390x844 and runs every quality gate. After it passes, the viewport screenshots get checked by eye.",
        out: "PASS or FAIL with numbers",
      },
      census2: {
        label: "New census",
        brief: "Rescans the repo and keeps the old census as a baseline.",
        text: "Rescans the repo into a new census. The old census stays as the baseline.",
        out: "new census.json",
      },
      diff: {
        label: "Diff",
        brief: "Compares the old and new census and lists what changed.",
        text: "Compares the old and new census. Exit code: 0 no change, 1 changes found, 2 error.",
        out: "list of skills added, removed, renamed, or changed",
      },
      edit: {
        label: "Patch data",
        brief: "Patches only the cards and facts the diff named.",
        text: "Patches only what the diff names: cards, cheat rows, scenario references, counts, install lines, version, commit, and date.",
        out: "updated draft data",
      },
      build2: {
        label: "Build",
        brief: "Rebuilds the page from the updated data.",
        text: "Rebuilds index.html from the updated data.",
        out: "index.html",
      },
      verify2: {
        label: "Verify",
        brief: "Runs the same gates again with the new card count.",
        text: "Runs again with the new card count. The quality gates are the same as for the first build.",
        out: "PASS or FAIL with numbers",
      },
    } satisfies Record<FlowId, { label: string; brief: string; text: string; out: string }>,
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
      js: { k: "0", t: "JavaScript errors", d: "Zero errors at 1280 and 390, including after every interaction." },
      overflow: { k: "0", t: "Horizontal overflow", d: "overflowX stays at 0, also after the page is scrolled." },
      colors: { k: "10", t: "Allowed colors", d: "Only the five pastels and five neutrals. Any other hex fails." },
      cards: { k: "=", t: "Cards equal skills", d: "Card count must match the skill count from the census." },
      scroll: { k: "18.5", t: "ms median scroll limit", d: "Median frame time while scrolling must stay under 18.5 ms." },
      interactions: { k: "10+", t: "Interactions tested", d: "Diagrams, search, chips, cards, tasks, scenarios, copy, and install tabs." },
      banned: { k: "3", t: "Banned patterns", d: "No scroll into view, backdrop filter, or content-visibility on sections." },
      todo: { k: "0", t: "Leftover TODO-TEXT", d: "Fails while any TODO-TEXT marker or draft placeholder remains." },
    } satisfies Record<GateId, { k: string; t: string; d: string }>,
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
    title: "Nine cheatsheets <m3>already built</m3>",
    lead:
      "These are local builds from each owner's public repo, not the owners' own sites. The catalog lists them all and opens each cheatsheet.",
    metaNote: "The catalog also has a Meta section for {names}.",
    and: " and ",
    open: "Open the catalog",
  },
  catalog: {
    eyebrow: "Catalog",
    title: "Nine cheatsheets from <m3>public repos</m3>",
    lead:
      "Every page here is a local build from the skill-cheatsheet kit. None is an official site of the repo owner. The owner's GitHub or homepage is linked on each card and on each cheatsheet page. Each cheatsheet is in English and Indonesian.",
    metaEyebrow: "Meta",
    metaTitle: "About cyuberpunk's <m>plugins and tools</m>",
    metaLead:
      "Kept apart from the five above, because these are cheatsheets for the skill-cheatsheet plugin and for inisiasi, not for other people's skill bundles.",
    openCheatsheet: "OPEN",
    shotAlt: "Screenshot of the {name} cheatsheet: top of the page",
  },
  detail: {
    sectionLabel: "Official sources",
    back: "Back to catalog",
    officialGithub: "Official source on GitHub: {name}",
    officialHome: "Official homepage: {name}",
    officialBulletin: "Official source: {name}",
    officialNpm: "Official source on npm: {name}",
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
    about: "A plugin that builds interactive cheatsheets from skill repos.",
    legal: "MIT. Copyright 2026 cyuberpunk",
    code: "Source: {link}.",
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
      countLabel: "63 skills",
      builtFrom: "v0.15.51, commit c6a1d76, 11 Dec 2026, MIT, Lauren Tan",
      blurb:
        "The pstack plugin from the cursor/plugins repo. This cheatsheet was built from that pstack folder, not from poteto/pstack, which returns 404.",
      official: ["GitHub (cursor/plugins, pstack folder)"],
    },
    "addyosmani-agent-skills": {
      countLabel: "26 skills",
      builtFrom: "plugin v0.6.19, commit 57d90c8, MIT",
      blurb: "Also ships 10 commands, 5 agents, and 7 hook files, from the public addyosmani/agent-skills repo.",
      official: ["GitHub (addyosmani/agent-skills)"],
    },
    "mattpocock-skills": {
      countLabel: "40 skills",
      builtFrom: "plugin v1.3.2, commit 8497ce4, 12 Dec 2026, MIT",
      blurb: "27 official, 9 beta, 4 other, from the public mattpocock/skills repo.",
      official: ["GitHub (mattpocock/skills)", "AI Hero newsletter (README link)"],
    },
    "obra-superpowers": {
      countLabel: "15 skills",
      builtFrom: "v7.0.2, commit 22f0b46, MIT",
      blurb: "15 skills from plan to merge, from the public obra/superpowers repo.",
      official: ["GitHub (obra/superpowers)"],
    },
    "emilkowalski-skills": {
      countLabel: "22 skills",
      builtFrom: "plugin v1.0.0, no release tags, commit 8191efe, 10 Dec 2026, MIT",
      blurb: "5 of them can only be called by the user, from the public emilkowalski/skills repo.",
      official: ["GitHub (emilkowalski/skills)", "Official homepage (aiforui.dev/skills)"],
    },
    "nutlope-hallmark": {
      countLabel: "1 skill",
      builtFrom: "plugin v2.0.0, no release tags, commit 04977e1, 11 Nov 2026, MIT",
      blurb:
        "One skill for designing pages that do not look AI-generated, from the public Nutlope/hallmark repo (the skills/hallmark folder only). 9 scenarios, taken from the README and SKILL.md.",
      official: ["GitHub (Nutlope/hallmark, skills/hallmark folder)", "Official homepage (usehallmark.com)"],
    },
    "pbakaus-impeccable": {
      countLabel: "1 skill",
      builtFrom: "package v4.13.1, no release tags, commit 2c8eadf, 6 Dec 2026, Apache-2.0",
      blurb:
        "One skill with 24 commands plus a detect CLI, from the public pbakaus/impeccable repo. The 35 agent files and 7 hooks are per-tool copies of the same skill.",
      official: ["GitHub (pbakaus/impeccable)", "Official homepage (impeccable.style)"],
    },
    "miqdadbadjuber-anti-slop": {
      countLabel: "7 skills",
      builtFrom: "package v4.0.2, tag v4.0.2, commit 80ff9f6, 4 Dec 2026, MIT",
      blurb:
        "Loads as seven skills and ends with a Delivery Gate report, from the public miqdadbadjuber/anti-slop repo. The five groups on the page are our own grouping.",
      official: ["GitHub (miqdadbadjuber/anti-slop)"],
    },
    "jakubkrehel-skills": {
      countLabel: "17 skills",
      builtFrom: "plugin v1.23.0, no release tags, commit 672ae44, 19 Nov 2026, MIT",
      blurb:
        "17 skills for product interfaces, from the public jakubkrehel/skills repo. The five groups on the page are our own grouping.",
      official: ["GitHub (jakubkrehel/skills)", "Official homepage (interfaces.dev)"],
    },
    "alchaincyf-nuwa-skill": {
      countLabel: "16 skills",
      builtFrom: "SKILL.md v2.0.2, after tag v2.0.2, commit f6bd92f, 11 Dec 2026, MIT",
      blurb:
        "Nuwa distills a person into a perspective skill, and ships the 15 skills it already built (14 people, 1 topic), from the public alchaincyf/nuwa-skill repo. The source is in Chinese; the page is translated.",
      official: ["GitHub (alchaincyf/nuwa-skill)"],
    },
    "cyuberpunk-skill-cheatsheet": {
      countLabel: "1 skill",
      builtFrom: "plugin v0.1.0, no release tag, MIT",
      blurb:
        "A page about this plugin itself: 1 skill, 2 agents, 1 hook, and 6 scripts. The source is the GitHub repo that also holds this site.",
      official: ["GitHub (cyuberpunk/skill-cheatsheet)"],
    },
    "cyuberpunk-inisiasi": {
      countLabel: "2 skills",
      builtFrom:
        "mcp/package.json 0.1.1, no release tags, commit 097d58f, 29 Nov 2026, GPL-3.0-or-later. Published npm package: 0.1.0",
      blurb:
        "2 skills: inisiasi kicks off a project and selera keeps your preferences. The local MCP server with 10 tools, the 439-skill catalog and 56 SoT files are what the skills use, not skills the repo ships.",
      official: ["GitHub (cyuberpunk/inisiasi)", "inisiasi package on npm"],
    },
  } satisfies Record<CatalogSlug, CatalogText>,
};

export type Dict = typeof en;
