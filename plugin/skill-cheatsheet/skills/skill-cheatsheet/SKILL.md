---
name: skill-cheatsheet
description: Build an interactive, offline, single-file HTML cheatsheet for an agent-skill repo (a repo with SKILL.md files, plugin.json, commands, agents, hooks), in the language the user wants (English and Indonesian ship ready; any other language on request). Use when the user gives a skills repo URL or path and asks for a cheatsheet, explainer page, "web page of how to use these skills", or a verified update of an existing one. Covers repo census, template build, and a browser verification gate.
---

# skill-cheatsheet

Turns one agent-skill repo into one offline `index.html`: install tabs, a card per skill, two diagrams, a task picker, scenarios, and a printable table. All page copy is in one chosen language. `$SKILL` below means this skill's folder.

## Choose the language first
Pick it once, before the census, and use it for every UI string and every sentence you write:
1. A language the user names in the request ("in Japanese", "bahasa Indonesia", "auf Deutsch"): use it, whatever language the request is written in.
2. Otherwise the language the user writes in.
3. Otherwise English.

Codes `en` and `id` ship complete tables in `assets/locales/`. For any other language, copy `assets/locales/en.json` to a scratch file, translate every value (keep the keys, the HTML tags, and `{placeholders}`), and pass it as `--locale-file`. Official names, commands, flags, file paths and code are never translated. Card summaries, picker and scenario prose, and every `TODO-TEXT` replacement are written in the chosen language. Text quoted from the repo (`Original description: "..."`) stays in the repo's own language.

## Inputs
- Repo URL or local path. Output folder `<repo>-cheatsheet/` (e.g. `/workspace/<repo>-cheatsheet/`).
- Needed in the footer: latest release tag (or the locale's "no release tag" text), commit short and full hash, commit time in Asia/Jakarta labeled WIB, license and copyright as in the repo.

## Steps
1. **Census.** `python3 $SKILL/scripts/repo_census.py <url-or-path> --out <out>/census.json` (pass `--pretty` to read it; pass `--under DIR` to count only SKILL.md under that folder). It lists SKILL.md files, frontmatter (`disable-model-invocation`), commands, agents, hooks, manifests, README install lines, and README-versus-folder gaps. The folder count is the card count. (Subagent `repo-reader` can do this and write a facts sheet.)
2. **Read.** Open the README and enough SKILL.md files to quote real rules. Install methods only as the README states; otherwise say, in the page language, that the README does not mention it. Quote numeric values verbatim; if the repo has none, skip the optional quick-reference section.
3. **Draft.** `python3 $SKILL/scripts/draft_data.py --census <out>/census.json --repo <repo> --out <out> --lang <code> [--locale-file <table.json>]`. It writes `<out>/src/` with every mechanical fact filled in the chosen language (names, quoted descriptions, flags, paths, counts, README install lines, version, commit, WIB date, license, a proposed five-color mapping), writes `src/locale.json` (the UI strings), and leaves `{{TODO-TEXT: ...}}` for anything needing judgment or prose. Find them with `grep -rn TODO-TEXT <out>/src` and replace each in the chosen language (data is in `data1.js` `data3.js` and `body.html`; no changes to `app.js`). Check the proposed grouping: exactly five categories d,b,v,r,s (pastels); split or merge as needed and say so on the page. Verify fails while any `TODO-TEXT` remains.
4. **Build.** `python3 <out>/src/build.py` fills the `{{t:key}}` UI tokens from `src/locale.json` and writes `<out>/index.html` with `<html lang="<code>">`.
5. **Verify.** `python3 $SKILL/scripts/verify.py --root <out> --cards <N> --search <term> --search-expect <k> --tools <t> --tool-contains "<install cmd>" --life-node <id> --ship-node <id> --lang <code>`. Fix and rebuild until exit code 0. (Subagent `cheatsheet-verifier` runs it read-only.)
6. **Look.** Open `verify-out/shot-viewport-*.png` (and `shot-*.png`) and check them by eye. Report path, counts, commit, verify numbers, and every `?` or un-rechecked figure.


## Sourced flow and examples (single-skill and multi-skill)
The census sets `mode` to `single-skill` when there is exactly one SKILL.md (identical copies in `.cursor/` or `.claude/` folders are collapsed to one card) and `multi-skill` otherwise. It also writes `source_files` in citation order: README first, then `docs/`, other markdown, `examples/`, then the skill files. Pass `--under DIR` to count only SKILL.md under that relative directory (use this when the user points at a subfolder such as `skills/hallmark`); the root README and `docs/` are still sourced.

`draft_data.py` then fills a sourced flow and sourced scenarios, and leaves `{{TODO-TEXT}}` only when the docs do not supply a fact. Every extracted item has a `src` file path. Do not invent prompts, flags, or steps. Prefer the README, then the other docs, then SKILL.md.

- **Single-skill.** A 5-step flow (trigger, inputs, phases, outputs, verify), 6 to 10 cases with the exact prompt to type, and a page section for options, flags, and edge cases.
- **Multi-skill.** One overall flow near the top (how the skills chain, 4 to 6 steps) and 3 to 5 cross-skill scenarios with exact prompts. Each closed card shows a one-line purpose and one example prompt. Up to 3 extra examples, plus options and edge cases, go in the existing card detail, which stays collapsed until opened.

`verify.py` checks these budgets: `#alur` is present, the flow and scenario counts sit in the ranges above, each closed card shows at most one example and stays within the visible-text cap, extras stay inside the cap, and every `src` points at a census `source_files` path.

## Update an existing cheatsheet
Each `<out>/` keeps `census.json` (baseline) and `src/locale.json` (its language), and the footer carries `data-commit`. Patch in the page's existing language unless the user asks for another one (then regenerate with `--lang`).
1. `python3 $SKILL/scripts/repo_census.py <repo> --out /tmp/new-census.json`, then `python3 $SKILL/scripts/census_diff.py <out>/census.json /tmp/new-census.json` (NEW may also be a repo path or git URL; `--json` for machine output). Exit 0 = nothing changed, 1 = changed.
2. Patch only what the diff names: added, removed or renamed skills (cards in `data1.js`, `CHEAT` rows, `SCN` and `TASKS` references, counts in `body.html`), changed descriptions or `disable-model-invocation` (the card `inv`, `cmd`, `x`), install lines (`TOOLS`), version, commit and date in the footer, and the five-color grouping if a skill moved.
3. Copy the new census over `<out>/census.json`, rebuild, re-run `verify.py` with the new `--cards`, look at the screenshots, and report the diff.

## Rules (full detail in `references/AGENTS.md` and `references/DESIGN.md`)
- Colors: only `#FFE8A3 #BCDCF7 #C3EBD2 #F8CBDC #DCD1F6` plus `#ffffff #f3f3f3 #0d0d0d #0d0e10 #646f79`. Emphasis with highlight, bold, underline.
- Never `scrollIntoView` (set `nav.scrollLeft` / `window.scrollTo`), never `backdrop-filter` (even in text). Search debounce 120ms. `.card{content-visibility:auto;contain-intrinsic-size:auto 120px}`, no content-visibility on sections.
- No em or en dashes in page copy, in any language. Write issue numbers as `isu 445`, never `#445`.
- Page writing: follow `references/COPY.md`. Plain verbs, specific facts from the docs, no AI-slop phrasing (English or Indonesian). Run `scripts/copy_lint.py` and pass `--slop-fail` to `verify.py` on new pages.
- Do not invent commands, harness support, versions, or numbers. Mark unknowns `?` or the locale's "README does not mention" text. Card examples carry the locale's `illustrative` label (`illustrative example` / `contoh ilustrasi`). Cover every shipped skill, even ones the README forgot; leftover non-skill files go in the report only.
- Comparison figures copied from an earlier cheatsheet must be flagged as not re-checked.

## Verification gate (all must hold)
0 JS errors at 1280x800 and 390x844 (also after interactions), overflowX 0, `--slop-fail` clean on new pages, `<html lang>` equals the chosen language, no `{{t:` token left, no UI string from another shipped language in the page, card summaries not mostly in the wrong language (en/id check), hex allow-list only, cards equal repo skill count, rAF scroll median about 16.7ms, interactions pass (tool tabs and arrow keys, both diagrams, search, chips, card, open-all, picker, every scenario, copy, cheat rows, nav), and viewport screenshots reviewed. Full-page shots are blank under content-visibility unless the override in `verify.py` is applied.

## Files
- `scripts/`: `repo_census.py`, `draft_data.py` (census to draft `src/`, takes `--lang`), `census_diff.py` (update mode), `build.py`, `verify.py` (`--help`, or `--config verify.config.example.json`), `copy_lint.py` (AI-slop phrases, EN and ID), `hex_check.py` (also the PostToolUse hook in this plugin: warns, never blocks).
- `assets/locales/` (`en.json`, `id.json`: every UI string and every sentence `draft_data.py` writes) and `assets/template/src/` (starter, placeholders) and `assets/template/optional/` (quick-reference demo, only if the repo has concrete values).
- `references/AGENTS.md` (workflow, truth rules, report format), `references/DESIGN.md` (tokens, components), `references/COPY.md` (page writing; credits antislop-copywriting and better-writing).
- Requires `python3`, `git`, and for verify: `pip install --break-system-packages playwright` plus system Chrome at `/usr/bin/google-chrome` (override with `--chrome`).
