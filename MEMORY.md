# MEMORY.md

Short project memory for people and agents picking this repo up. Keep it current when something big changes.

## What this is

skill-cheatsheet turns a skill repo into one offline, browser-tested `index.html` cheatsheet, in the language the user asks for. The repo holds the plugin and the marketing/catalog site for it.

- Live: https://cheatsheet.cyuber.work (English at `/`, Indonesian at `/id`)
- Repo: https://github.com/cyuberpunk/skill-cheatsheet

## Stack

Vite+ (`vp`), React 19, TanStack Start (static prerender, every route), Tailwind v4, shadcn on Base UI, Reicon icons, Motion for the hero word, Cloudflare Workers static assets.

## Layout

- `plugin/skill-cheatsheet/`: the plugin (1 skill, 2 agents, 1 hook, Python scripts).
  - `skills/skill-cheatsheet/assets/template/src/`: the kit (body.html, data1-3.js, app.js, css, locale.json, build.py).
  - `assets/locales/en.json`, `id.json`: UI strings filled through `{{t:key}}` tokens.
  - `scripts/`: repo_census, draft_data, sourced_flow, build, verify, hex_check.
- `src/`: the site. `catalog.ts` is the structural catalog, `i18n/en.ts` and `id.ts` hold all copy, `pages/` and `routes/` (+ `routes/id/`) are the pages.
- `public/cheatsheets/<owner>-<repo>/index.html`: generated cheatsheets, committed here. One file each, the kit sources are not stored.
- `public/shots/<name>.webp`: catalog previews, 960x600, light theme, top of the page at 1280x800.
- `vite.config.ts`: has a `slugs` list for prerender. `wrangler.jsonc`: worker config.

## Changelog

- Plugin and bilingual site first release.
- Light and dark mode, no flash, follows the system by default, stored in localStorage key `theme`.
- Skill output language follows the request (explicit, then the user's language, else English).
- Contrast fixes in both themes (audit: 0 failures, minimum 4.63:1).
- Rotating hero language word: Motion, per-script handwritten fonts, Inclusive Sans site-wide, no clipping, CLS 0.
- Typography scale (16px base, 1.25 ratio), trimmed marketing copy.
- Catalog detail page: compact icon-only toolbar, cheatsheet in a rounded frame, fullscreen and download icons.
- Catalog cards: no license row, text max 4 lines, bold OPEN, icon links, equal height.
- Command blocks are 13.5px in the cheatsheets and the template (14px in the site).
- Fixed ASCII wave background on every page, reacts to the pointer and clicks, off for reduced motion.
- Generator: single-skill repos get a 5-node flow, 6 to 10 scenarios, options and edge cases. Multi-skill repos stay compact: 4 to 6 flow nodes, 3 to 5 scenarios, one example per card, extras folded. Every point cites a source file. verify fails on stray code and empty options.
- Four new catalog entries: Nutlope/hallmark (1 skill), pbakaus/impeccable (1), miqdadbadjuber/anti-slop (7), jakubkrehel/skills (16). Catalog now has 9 cheatsheets plus 2 meta.
- Generator writing: `references/COPY.md` plus `scripts/copy_lint.py` (EN and ID slop phrases, drawn from antislop-copywriting and better-writing). `verify.py --slop-fail` turns hits into a failure. Existing catalog pages are not mass-rewritten yet.
- Generator v2 (2026-12-12): pages are bilingual by default (EN and ID in one file, EN first, `?lang=` or the saved choice overrides), dark by default with a light toggle (`boot.js`), comfortable type for the catalog iframe (16px body at 1.65, 14px secondary, 13.5px code, 32px h1 max, 22px h2, 980px width, 56px section gaps; the 14px compact scale was dropped on 2026-12-12 as too tight), minimal look with dot and rounded-bar indicators only, skills as one column of accordion rows that open to full height, and no comparison section (source-independent rule in SKILL.md and COPY.md). `draft_data.py` writes `src/en/` and `src/id/`, `build.py` merges them, `drop_flagged_examples.py` removes repo examples that trip the slop or hex checks, and `verify.py` checks themes, languages, contrast in both themes, one column, no clipping, the 16/14 type scale, and overflow at 1053, 390 and 347px. Existing catalog pages are untouched by this change.
- Generator v3 (2026-12-12): languages are dynamic. Default `--langs en,id --default-lang en`; `--lang ru` gives RU first with an RU/EN switch; any list (`--langs en,id,ru,ja,de`) shows every language. `boot.js` builds the switch buttons from the language list. Languages without a shipped locale fall back to English and stay marked `untranslated` until the agent translates `src/<lang>/locale.json`. Every view is fully localized, prompts included (copyable prompts in the view's language, source still cited); only code, commands, flags, paths, names and engineering terms stay English. `verify.py` fails English prose in a non-English view, untranslated locale keys (`--allow-untranslated` for smoke tests) and a switch whose button count differs from the language count. English singulars fixed (1 skill, 1 way, 1 command).
- Flow diagrams (2026-12-12): #lifeSvg and #shipSvg fit their viewBox to the drawn content plus 21 units on each side (fitViewBox in app.js), and CSS keeps the natural size, scaling down only to fit the container on desktop; phones keep natural size and scroll inside .diagram. Before, the fixed viewBox (life 0 0 900 360, ship -8 -8 916 256) left large empty bands, and the 5-node impeccable flow was cut off on the right. verify.py fails dead space over 24 units on any side or any node, text or edge clipped by the viewBox, SVG or container.
- Catalog regen to v3 (done 2026-12-12): all 11 of 11 catalog entries are regenerated on v3 (EN+ID, verify --slop-fail PASS, light 960x600 shots): anti-slop, impeccable, hallmark, skill-cheatsheet, inisiasi (2 skills), superpowers (15), jakubkrehel-skills (17), emilkowalski-skills (22), agent-skills (26), mattpocock-skills (40), cursor-pstack (63, v0.15.51, commit c6a1d76). skill-cheatsheet is drafted from the local plugin (the GitHub copy is still v1). All work is pushed to origin/main and deployed to https://cheatsheet.cyuber.work (13 Dec 2026). Pipeline on the box (/workspace/skc-v3-all): draft_data.py, fill3.py, then fixmap.py and fixaria.py, then build.py and verify.py.
- Catalog entry 12 (2026-12-13): alchaincyf-nuwa-skill (16 skills: huashu-nuwa plus 15 example perspective skills, commit f6bd92f, 11 Dec 2026, MIT, SKILL.md v2.0.2, package.json says 2.0.1), v3 EN+ID, verify --slop-fail PASS, shot nuwa-skill.webp. The repo is Chinese-first; prose is translated. Committed locally on main, not yet pushed or deployed. Sources on the box: /workspace/skc-nuwa-skill (spec.json, d/). Cloning on the box stalls; clone on the Mac and copy over.

## Deploy

Needs the owner's explicit yes each time. Never push or deploy on your own.

1. `vp build` (typecheck with `pnpm typecheck` first).
2. `git push origin main`.
3. `pnpm run deploy` (runs `vp build && wrangler deploy`). Worker name `skill-cheatsheet`, custom domain route `cheatsheet.cyuber.work` in `wrangler.jsonc`.
4. Verify the live routes: `/`, `/catalog`, every `/catalog/<slug>`, `/how-it-work`, plus the `/id` versions. Check status 200, 0 JS errors, no horizontal overflow.

wrangler must already be logged in on the machine. Do not put tokens in the repo.

## Add a cheatsheet to the catalog

1. Generate it with the skill (`--lang id` to match the catalog), fill every TODO from cited docs, and make `verify.py` PASS.
2. Copy `index.html` to `public/cheatsheets/<owner>-<repo>/`.
3. Make a 960x600 webp preview in `public/shots/`.
4. Add the slug to `CatalogSlug` and `CATALOG` in `src/catalog.ts` (owner, repo, count, tone, official links, asset, shot).
5. Add `catalogItems[slug]` in both `src/i18n/en.ts` and `id.ts` (countLabel, builtFrom with version, commit, date, license, blurb, official labels).
6. Add the slug to `slugs` in `vite.config.ts`. Update any "N cheatsheets" copy in the i18n files and README.
7. `pnpm typecheck`, `vp build`, run the gates, commit.

## Gates before any push

- Routes: every slug, EN and ID, desktop (1280) and mobile (390): 0 JS errors, overflowX 0, CLS 0, iframe loads.
- Contrast audit over all pages, both themes.
- Theme gate: no flash, follows system, persists, light and dark pages.
- Each cheatsheet: `verify.py` PASS.

## House rules

- Palette only: pastels `#FFE8A3 #BCDCF7 #C3EBD2 #F8CBDC #DCD1F6`, neutrals `#ffffff #f3f3f3 #0d0d0d #0d0e10 #646f79`.
- No em or en dashes, no backdrop-filter, no scrollIntoView.
- Copy follows the writing rules in `plugin/skill-cheatsheet/skills/skill-cheatsheet/references/COPY.md`: plain, specific, no filler. New pages also run `copy_lint.py`.
- Cheatsheet content is Indonesian in the catalog. Site copy is bilingual.

## Known caveats

- The 7 older cheatsheets were not regenerated with the newest generator, and the stock verify selectors do not fit their page structure.
- `assets/template/optional/` is still the Indonesian example.
- The contrast audit can flag the install tabs mid-transition. Settled colors pass.
- Impeccable counts (35 agent files, 7 hooks) are per-tool copies of one skill. The groupings on anti-slop and jakubkrehel pages are our own, and the pages say so.
- Hero: CJK and Thai render upright, the period sits tight after "Indonesia".
