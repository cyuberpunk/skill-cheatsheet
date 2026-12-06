# AGENTS.md — Skill-bundle cheatsheet kit

> **Plugin layout note.** This copy ships inside the `skill-cheatsheet` plugin. Paths below that say `tools/` now live in `../scripts/`:
> `scripts/build.py`, `scripts/verify.py` (takes CLI args, no editing needed), `scripts/repo_census.py` (step "Repo-reading checklist" in one command), `scripts/hex_check.py`, `scripts/draft_data.py` (census to a draft `src/`), `scripts/census_diff.py` (update mode).
> The starter `src/` tree is `../assets/template/` (placeholders `{{LIKE THIS}}`, no repo content). The `/workspace/*-cheatsheet` folders named below exist only on the original box; the template replaces them as the starting point.


Use this file with `DESIGN.md` and `../scripts/` to build a new interactive cheatsheet for any agent-skill repo, at the same quality as the five already shipped:

- `/workspace/pstack-cheatsheet` (first page; `src/part1.html`–`part4.html`, no `build.py`)
- `/workspace/agent-skills-cheatsheet` (first 7-file pipeline)
- `/workspace/mattpocock-skills-cheatsheet`
- `/workspace/superpowers-cheatsheet`
- `/workspace/emilkowalski-skills-cheatsheet` (canonical `src/` + `verify.py`; copy from here)

The deliverable is one offline `index.html` with inline CSS and JS. Start from `../assets/template/src/` (copy it to `<repo>-cheatsheet/src/`), then replace every `{{PLACEHOLDER}}` with data and body copy from the repo. Put the new page at `/workspace/<repo>-cheatsheet/`.

## Job

Build a mature, interactive HTML cheatsheet that teaches how to install and use every skill the target repo actually ships, with real examples, diagrams, and a printable table.

## Anti-jobs

- Do not invent install commands, harness steps, easing values, durations, springs, or tool support the README or skill files do not state.
- Do not pad a small repo with invented skills or sections. Optional sections exist only when the repo has that content. A single-skill repo still gets a full sourced flow and 6 to 10 cases; a multi-skill repo gets a short overall flow and a few scenarios, within the budgets in "Sourced flow and examples".
- Do not add colors outside the allow-list in `DESIGN.md`.
- Do not guess. Write `?` or `README does not mention` and say so on the page.
- Do not write exploits, send messages, or install the skills into a user's tools.

## Page copy

- All user-visible copy is in **one chosen language**: the language named in the request, else the language the user writes in, else English. `en` and `id` ship complete tables in `assets/locales/`; for another language translate a copy of `en.json` and pass `--locale-file`. This file is English so any agent can follow it.
- Emphasis uses highlight (`<mark>` / `==...==`), bold (`<b>` / `**...**`), and underline (`<u>` / `__...__`). See `DESIGN.md`.
- Card examples carry the locale's `illustrative` label (**illustrative example** / **contoh ilustrasi**). They illustrate a real skill; they are not captured transcripts.
- No em dashes or en dashes in page content.
- Writing rules for agent-authored sentences are in `COPY.md`. Prefer plain verbs and facts from the docs. Avoid the AI-slop phrases listed there (English and Indonesian). Check with `../scripts/copy_lint.py`; pass `--slop-fail` to `verify.py` on new pages. Do not rewrite a phrase quoted from the repo.
- Do not write GitHub issue numbers as `#445`. That string is a hex false positive in `verify.py` / `hex_check.py`. Write `isu 445`.
- Do not put the string `backdrop-filter` anywhere in the HTML, even as a quoted CSS property. Verify greps the whole file.

Markup helper already in `app.js`:

```js
function md(s,mc){
  var out=esc(s);
  out=out.replace(/`([^`]+)`/g,"<code>$1</code>")
         .replace(/\*\*([^*]+)\*\*/g,"<b>$1</b>")
         .replace(/__([^_]+)__/g,"<u>$1</u>")
         .replace(/==([^=]+)==/g,'<mark class="m'+(mc||1)+'">$1</mark>');
  return out;
}
```

## Inputs

1. Repo URL.
2. Shallow-clone to `/tmp/<short-name>` and treat that clone as read-only source of truth.
3. Record, and print in the footer:
   - latest release tag, or the locale's "no release tag" text if none
   - full and short commit hash
   - commit time converted to Asia/Jakarta (UTC+7), labeled WIB
   - license and copyright as in the repo
4. Do not invent a version number from `plugin.json` or similar unless the repo itself publishes one.

## Repo-reading checklist

Count from the tree, not from marketing copy.

- Skill folders (usually `skills/*/SKILL.md`). The folder list is the source of truth for the card count.
- `commands/` and `agents/` (or subagents). If missing, say the repo has none.
- Hooks, if the repo ships them.
- Frontmatter, especially `disable-model-invocation`. Record which skills are user-typed only and which may auto-invoke. Record the plugin namespace (`/emil:nama`, `superpowers:nama`, and so on) exactly as the README states.
- Install methods **per tool**, only as the README (or official plugin manifest the README points to) states. If a harness is named but not documented, write `README does not mention` — Superpowers did this for six tools, including Cursor and Grok Build. Do not invent `npx` or marketplace lines for other harnesses.
- Official maps, workflows, and skill-to-skill links (for example `ask-emil`, `using-superpowers`).
- README-versus-folder discrepancies (Emil's README Reference lists 20 skills and omits `write-swift`; the page covered all 21 and footnoted it).
- Leftover non-skill files. Mention them only in the report, not as cards (`skills/fix-layout-shift/Untitled` in Emil).
- Concrete numeric rules in SKILL.md or cheatsheets (easing, duration, spring). Quote them. Do not invent values. If the repo has none, do not add a quick-values demo.

## Sourced flow and examples

Go deep on flow and examples for every repo, not only single-skill ones, but keep the page scannable.

- Single-skill: 5-step flow from trigger to verify, 6 to 10 sourced cases with the exact prompt, plus options and edge cases on the page.
- Multi-skill: 4 to 6 overall flow steps (how the skills chain), 3 to 5 cross-skill scenarios with exact prompts. Closed cards show one-line purpose plus one prompt. Extra examples (up to 3), options, and edge cases stay in the collapsed card detail.

Cite every extracted item with its file path. README first, then `docs/`, other markdown, `examples/`, then SKILL.md. If the docs do not state a step or prompt, leave `{{TODO-TEXT}}` that names the file to read, or write that the README does not mention it. Do not invent.

`repo_census.py` records `mode` and `source_files`. Identical skill copies in tool-specific folders are collapsed to one card. `--under DIR` limits which SKILL.md files count, when the user points at a subfolder. Test and fixture directories are skipped.

`verify.py` enforces the budgets above, the visible-text cap on closed cards, and source traceability.

## Draft and update

- Draft: `python3 ../scripts/repo_census.py <repo> --out <out>/census.json`, then `python3 ../scripts/draft_data.py --census <out>/census.json --repo <repo> --out <out> --lang <code>` (refuses to overwrite an existing `<out>/src`). Mechanical facts are filled from the census and README; judgment and Indonesian prose are `{{TODO-TEXT: ...}}`. `grep -rn TODO-TEXT <out>/src` is the work list, and verify fails until it is empty (`--allow-placeholders` only to test rendering). The proposed five-color mapping comes from the repo's own folder groups, then README headings; otherwise it is cut evenly and flagged. Confirm or redo it by judgment, and explain splits and merges on the page.
- The draft draws one LIFE node per color group and no arrows (the official order is a judgment call), one sample task and scenario, and one `CHEAT` row per skill; extend them by hand.
- Update: `python3 ../scripts/census_diff.py <out>/census.json <new census.json | repo path | git URL> [--json]`. It reports skills added, removed and renamed, changed descriptions, `disable-model-invocation`, other frontmatter, commands, agents, hooks, README install lines, manifests, version and commit. Exit 0 no change, 1 changed, 2 error. Patch only the named cards and data, replace `<out>/census.json`, rebuild, verify with the new `--cards`, and report the diff. The footer's `data-commit` holds the commit the page was built from.

## Mapping onto five colors

The page always uses the five pastels in `DESIGN.md`. CSS slots are fixed: `--p-define` `d`, `--p-build` `b`, `--p-verify` `v`, `--p-review` `r`, `--p-ship` `s`.

Start from the **repo's own groups**. Split or merge only as needed to land on five, and **state the split or merge on the page**. Examples we actually used:

- Superpowers: 4 repo groups; Collaboration was split into Rencana & eksekusi and Review & selesai.
- Emil: 4 groups in `ask-emil`; the main flow was split into Bangun and Cek & kirim; `write-swift` kept its own color, not silently merged.
- agent-skills: 7 repo groups were merged into five (Define & Plan, Build, Verify, Review, Ship).

Do not invent a grouping the repo does not support.

## Page section order

Required, in this order, as used from agent-skills onward:

1. **Hero** (`#top`) — title, short lead, two CTAs, copyable first steps, stats strip.
2. **Pasang** (`#pasang`) — tool-install tabs (`#toolChips`, `#toolPanel`) and, when useful, a comparison matrix (`#matrixBody`).
3. **Alur** (`#alur`) — workflow diagram (`#lifeSvg`, `#lifeDetail`). Clickable SVG nodes, one selected by default.
4. **Cara panggil / muat** (`#muat`) — how skills are invoked or injected (`#shipSvg`, `#shipDetail`). agent-skills used `#command` for slash commands instead when that was the repo's shape.
5. **Explorer** (`#skill`) — search `#q` (120ms debounce), category chips `#chips`, count `#resCount`, `#toggleAll`, card grid `#grid`.
6. **Pemilih** (`#pilih`) — situation picker `#tasks` and recommended chain `#rec`. Skill names jump to the open card.
7. **Skenario** (`#skenario`) — tabs `#scnTabs`, stepper `#scnChain`, detail `#scnDetail` with copyable prompt, `#scnPrev` / `#scnNext` / `#scnCnt`, output sketch `#scnOut`.
8. **vs lain** (`#banding`) — comparison table with earlier bundles. If a number was not re-checked against that repo in this run, say so on the page and in the report.
9. **Tabel** (`#cheat`) — printable cheat table `#cheatBody`, `#legend`, `#printBtn`. Print CSS already hides everything except this section.

Optional, only when the repo has the content:

- Quick-reference values and a light demo (`#nilai` on Emil).
- Curated library list (`#pustaka` on Emil).
- Hard rules (`#aturan` on Superpowers).
- Command catalog (`#command` on agent-skills).

pstack used an earlier outline (`#panggil`, `#peta`, `#setup`) and no tool-tab matrix. New pages follow the later outline above.

Required interactive contracts, already wired in `app.js` (keep these element IDs):

`toolChips`, `toolPanel`, `matrixBody`, `lifeSvg`, `lifeDetail`, `shipSvg`, `shipDetail`, `q`, `chips`, `resCount`, `toggleAll`, `grid`, `tasks`, `rec`, `scnTabs`, `scnChain`, `scnDetail`, `scnPrev`, `scnNext`, `scnCnt`, `scnOut`, `cheatBody`, `legend`, `printBtn`, `toast`.

Copy buttons say Copy (locale key `copy`) and, on success, Copied (`copied`), with a toast.

## Data shapes

`data1.js` — `CATS` (`id`, `name`, `mk`) and `SK[]`:

| field | meaning |
| --- | --- |
| `n` | skill folder name |
| `c` | category id `d` `b` `v` `r` `s` |
| `g` | short sub-tag |
| `inv` | how it is triggered (values depend on the repo: `user` / `model`, or Superpowers `boot` / auto) |
| `cmd` | invocation note |
| `d` | one-line description (may use `md()` markup) |
| `t` | "Pakai saat" |
| `i` | example input |
| `o` | array of expected-output lines (labeled with the `illustrative` string) |
| `s` | see-also skill names (must exist in `SK`) |
| `x` | notes |

`data2.js` — `TOOLS` (`name`, `lvl`, `inst` as `[label, command][]`, `inv`, `upd`, `note`, `src`, `mx` for the matrix), plus `LIFE` and `SHIPG` node arrays (`id`, `x`, `y`, `w`, `h`, `fill`, optional `dash`, `t`, `s`, `d`).

`data3.js` — `TASKS` (`id`, `l`, `p`, `steps:[{n,w}]`), `SCN` (`id`, `t`, `steps`, prompt, output), `CHEAT` rows. Every `steps[].n` / `sk` must be a real skill name.

Validate before build: `SK.length` equals the repo skill count; every see-also and stepper name exists; no duplicate `LIFE`/`SHIPG` ids inside one diagram (ids may repeat across the two SVGs).

## Truth rules

- Quote numeric and policy text from SKILL.md, STANDARDS, and root cheatsheets. Do not invent easing curves, times, or spring settings.
- Cover every shipped skill, including ones the README forgot.
- Comparison figures taken from earlier cheatsheets must be flagged when they were not re-checked in this run.
- Footer cites the commit, date (WIB), and license.

## Build pipeline

Canonical concat, implemented by `../scripts/build.py` (a copy already sits in the template `src/`):

```
head.css.html     doctype, <html lang="{{t:_lang}}"> (filled from locale.json), <head>, <style>, tokens, shared CSS
extra.css.html    repo-specific CSS only (continues the same <style>)
body.html         starts with </style></head><body> … sections …
data1.js          starts with <script>
data2.js
data3.js
app.js            ends with </script></body></html>
```

```text
python3 src/build.py   # writes ../index.html
```

pstack was assembled from `part1.html`–`part4.html` instead. Do not go back to that split.

`app.js` navigation: IntersectionObserver sets `aria-current` and `nav.scrollLeft` (center the active link). `jumpTo` uses `window.scrollTo`, never `scrollIntoView`.

If nav items do not fit on one line at 1280, shorten labels (for example "Quick values" to "Values"). A clipped first item usually means `scrollLeft` is compensating for overflow.

## Performance rules (from the pstack lag incident)

The first page lagged on the user's machine. These rules were applied after that report and are mandatory on every later page:

| Rule | Why |
| --- | --- |
| No `scrollIntoView`, not even in comments | The nav observer used it and jerked the horizontal nav and the page. Set `nav.scrollLeft` directly. |
| Debounce `#q` input by 120ms | Typing re-rendered every card on each keystroke. |
| `.card{content-visibility:auto;contain-intrinsic-size:auto 120px}` | Off-screen cards were costing layout. |
| No `content-visibility` on `section` | Tried, then removed: it broke sticky toolbars and caused scroll jumps. |
| No `backdrop-filter` | Costly paint, and verify forbids the string. |
| No heavy box-shadow transitions on large lists | Cards may gain `--shadow-card` on hover only. |
| Keep the DOM modest | One page, no libraries. |

Also honor `@media (prefers-reduced-motion: reduce)` already in `head.css.html`.

Horizontal overflow at 390 is usually a grid set to `1fr` (min-content of a `min-width:640px` table) or an uncontained SVG. Use `minmax(0,1fr)`, wrap tables in `.tablewrap`, and keep `.diagram{overflow-x:auto}` with `svg{min-width:720px}`. Show `.diagram .hint` on small screens (the copy "Geser diagram ke samping…" is already in later pages).

## Verification gate

Run `python3 ../scripts/verify.py --root <dir> --cards N [--search TERM --search-expect K --tools T --tool-contains TXT --life-node ID --ship-node ID --scenarios S --cheat-rows R]`. No editing of the script; see `--help`. Exit code 0 means PASS. Run `python3 ../scripts/repo_census.py <path-or-url> --pretty` first for the card count and README gaps.

Launch, as in the file:

```python
chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
```

If Playwright is missing: `pip install --break-system-packages playwright`. Use system Chrome; do not download a second browser.

Gates that must pass:

- 0 JS errors (pageerror and console error) at 1280×800 and 390×844, including after interactions
- `document.documentElement.scrollWidth - clientWidth === 0` before and after the scroll test
- Hex grep of the whole HTML is only `#ffe8a3 #bcdcf7 #c3ebd2 #f8cbdc #dcd1f6` plus `#ffffff #f3f3f3 #0d0d0d #0d0e10 #646f79`
- `scrollIntoView` count is 0, `backdrop-filter` count is 0
- `#grid .card` count equals the repo skill count
- rAF scroll test: frame-time median about 16.7ms
- Interactions: tool tabs and arrow keys, both diagrams, search, a category chip, open one card, `illustrative` label, open-all / close-all, picker, every scenario stepper, a copy button, cheat-row count, nav current after a scroll to `#alur`
- Screenshots: a real viewport shot of the explorer (full-page `content-visibility:auto` cards go blank). Then inject `.card{content-visibility:visible!important}` and write `shot-desktop.png` / `shot-mobile.png`. Look at the shots, including a viewport crop of the diagram. Do not trust a full-page PNG unseen.

## Report back

Plain text:

- Path to `index.html`
- Counts and the five-color grouping, including any split or merge
- Version and commit (hash, WIB time, tags or the lack of them)
- Notable repo facts (user-only skills, README gaps, install limits)
- Verification numbers (errors, overflow, cards, frame median)
- Ambiguities (`?`, un-rechecked comparison figures, leftover files)

