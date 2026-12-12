---
name: skill-cheatsheet
description: Build an interactive, offline, single-file HTML cheatsheet for an agent-skill repo (a repo with SKILL.md files, plugin.json, commands, agents, hooks), multilingual (English and Indonesian by default with English first; any languages the user names, each fully localized, with a switch built from the language list; dark theme by default with a light toggle). Use when the user gives a skills repo URL or path and asks for a cheatsheet, explainer page, "web page of how to use these skills", or a verified update of an existing one. Covers repo census, template build, and a browser verification gate.
---

# skill-cheatsheet

Turns one agent-skill repo into one offline `index.html`: install tabs, one accordion row per skill, two diagrams, a task picker, scenarios, and a printable table. The page carries English and Indonesian unless the user names other languages, opens in the first language and dark theme, and switches language and theme in place. `$SKILL` below means this skill's folder.

## Languages: EN and ID by default, any set on request
`draft_data.py` drafts one `src/<lang>/` folder per language from the same census, `build.py` merges them into one file, and the header switch swaps the whole page without a reload. The switch buttons are built from that language list (uppercase code, one per language, hidden when there is one); nothing is hardcoded. The first language in `src/langs.json` is the default; `?lang=<code>` in the URL or the reader's last choice overrides it.

| User asks for | Flags | Default | Switch |
|---|---|---|---|
| nothing | `--langs en,id --default-lang en` (the default) | en | EN ID |
| one language, e.g. Russian | `--lang ru` (same as `--langs ru,en --default-lang ru`) | ru | RU EN |
| several, e.g. five | `--langs en,id,ru,ja,de` (add `--default-lang` to pick) | first | all five |
| strictly one, no switch | `--langs ru --single` | ru | hidden |

- Only `en` and `id` ship UI tables in `assets/locales/`. For any other language `draft_data.py` falls back to the English table, marks every key in `src/<lang>/locale.json` as `untranslated` and prints a note. You then translate `src/<lang>/locale.json` yourself (every value; set `_name` to the language's own name and `untranslated` to `[]`). Verify fails while `untranslated` is not empty.
- **Full localization.** Everything a reader reads is in that view's language: summaries, "when to use", prompts, example outputs, scenario titles, steps and outputs, task labels, flow nodes, options and edge cases. Only code, CLI commands, flags, paths, skill and product names, and engineering terms (hook, commit, CI, breakpoint) stay in English. Never paste a SKILL.md sentence into a non-English view, quoted or not.
- **Prompts are prompts.** Every prompt field is a short, copyable instruction a user would type, in the view's language, naming the skill and a concrete target ("Buat halaman daftar dan ikuti antislop."). A doc paragraph is evidence for writing one, never the prompt itself; the row's `src` still cites the file it came from. Commands (`npx ...`, `/impeccable init`) stay as they are.
- Write every `TODO-TEXT` twice: English in `src/en/`, Indonesian in `src/id/`. Same facts, same skills, same counts; only the prose differs.
- Official names, commands, flags, file paths and code are never translated. Text quoted from the repo stays in the repo's language.

## Source-independent content
The page explains this one repo from its own README, docs and SKILL.md files. Never compare it with skills, bundles or cheatsheets from another owner or repo, never rank it against them, and never borrow their numbers. There is no comparison section. `verify.py` fails on a `#banding` section, and `references/COPY.md` lists the rule.

## Inputs
- Repo URL or local path. Output folder `<repo>-cheatsheet/` (e.g. `/workspace/<repo>-cheatsheet/`).
- Needed in the footer: latest release tag (or the locale's "no release tag" text), commit short and full hash, commit time in Asia/Jakarta labeled WIB, license and copyright as in the repo.

## Steps
1. **Census.** `python3 $SKILL/scripts/repo_census.py <url-or-path> --out <out>/census.json` (pass `--pretty` to read it; pass `--under DIR` to count only SKILL.md under that folder). It lists SKILL.md files, frontmatter (`disable-model-invocation`), commands, agents, hooks, manifests, README install lines, and README-versus-folder gaps. The folder count is the card count. (Subagent `repo-reader` can do this and write a facts sheet.)
2. **Read.** Open the README and enough SKILL.md files to quote real rules. Install methods only as the README states; otherwise say, in the page language, that the README does not mention it. Quote numeric values verbatim; if the repo has none, skip the optional quick-reference section.
3. **Draft.** `python3 $SKILL/scripts/draft_data.py --census <out>/census.json --repo <repo> --out <out>` (EN and ID; `--lang` or `--langs` per the table above). It writes one `<out>/src/<lang>/` per language with every mechanical fact filled in that folder's language (names, quoted descriptions, flags, paths, counts, README install lines, version, commit, WIB date, license, a proposed five-color mapping), writes `src/locale.json` (the UI strings), and leaves `{{TODO-TEXT: ...}}` for anything needing judgment or prose. In non-English folders every sourced English sentence becomes a TODO that names the language and the excerpt to work from; every prompt that is not a command becomes "copyable prompt in <lang>". Find them with `grep -rn TODO-TEXT <out>/src` and replace each in its folder's language (data is in `data1.js` `data3.js` and `body.html`; no changes to `app.js` or `boot.js`). Repo examples that are themselves slop samples (an anti-slop repo quoting bad copy) or carry off-palette hex values are left out of `ex`, `opts` and `edges`: run `python3 $SKILL/scripts/drop_flagged_examples.py <out>` before building. Check the proposed grouping: exactly five categories d,b,v,r,s (pastels); split or merge as needed and say so on the page. Verify fails while any `TODO-TEXT` remains.
4. **Build.** `python3 <out>/src/build.py` fills the `{{t:key}}` UI tokens from each `src/<lang>/locale.json` and writes one `<out>/index.html`: a `<template id="L-<lang>">` and an `APP.<lang>` script per language, plus `boot.js` (language and theme switch, default: first language and `dark`).
5. **Verify.** `python3 $SKILL/scripts/verify.py --root <out> --cards <N> --search <term> --search-expect <k> --tools <t> --tool-contains "<install cmd>" --life-node <id> --ship-node <id> --slop-fail --out <out>/verify-out`. It tests the default (EN, dark), then light, then ID. Fix and rebuild until exit code 0. (Subagent `cheatsheet-verifier` runs it read-only.)
6. **Look.** Open `shot-desktop-dark.png`, `shot-desktop-light.png`, `shot-desktop-id.png`, `shot-desktop-accordion.png` and `shot-mobile-*.png` and check them by eye. Report path, counts, commit, verify numbers, and every `?` or un-rechecked figure.


## Sourced flow and examples (single-skill and multi-skill)
The census sets `mode` to `single-skill` when there is exactly one SKILL.md (identical copies in `.cursor/` or `.claude/` folders are collapsed to one card) and `multi-skill` otherwise. It also writes `source_files` in citation order: README first, then `docs/`, other markdown, `examples/`, then the skill files. Pass `--under DIR` to count only SKILL.md under that relative directory (use this when the user points at a subfolder such as `skills/hallmark`); the root README and `docs/` are still sourced.

`draft_data.py` then fills a sourced flow and sourced scenarios, and leaves `{{TODO-TEXT}}` only when the docs do not supply a fact. Every extracted item has a `src` file path. Do not invent prompts, flags, or steps. Prefer the README, then the other docs, then SKILL.md.

- **Single-skill.** A 5-step flow (trigger, inputs, phases, outputs, verify), 6 to 10 cases with the exact prompt to type, and a page section for options, flags, and edge cases.
- **Multi-skill.** One overall flow near the top (how the skills chain, 4 to 6 steps) and 3 to 5 cross-skill scenarios with exact prompts. Each closed row shows the name, a dot with the group, and a one-line purpose. The example prompt, up to 3 extra examples, options and edge cases sit in the row's detail, which opens to full height.

`verify.py` checks these budgets: `#alur` is present, the flow and scenario counts sit in the ranges above, each closed card shows at most one example and stays within the visible-text cap, extras stay inside the cap, and every `src` points at a census `source_files` path.

## Update an existing cheatsheet
Each `<out>/` keeps `census.json` (baseline) and `src/locale.json` (its language), and the footer carries `data-commit`. Patch in the page's existing language unless the user asks for another one (then regenerate with `--lang`).
1. `python3 $SKILL/scripts/repo_census.py <repo> --out /tmp/new-census.json`, then `python3 $SKILL/scripts/census_diff.py <out>/census.json /tmp/new-census.json` (NEW may also be a repo path or git URL; `--json` for machine output). Exit 0 = nothing changed, 1 = changed.
2. Patch only what the diff names: added, removed or renamed skills (cards in `data1.js`, `CHEAT` rows, `SCN` and `TASKS` references, counts in `body.html`), changed descriptions or `disable-model-invocation` (the card `inv`, `cmd`, `x`), install lines (`TOOLS`), version, commit and date in the footer, and the five-color grouping if a skill moved.
3. Copy the new census over `<out>/census.json`, rebuild, re-run `verify.py` with the new `--cards`, look at the screenshots, and report the diff.

## Rules (full detail in `references/AGENTS.md` and `references/DESIGN.md`)
- Colors: only `#FFE8A3 #BCDCF7 #C3EBD2 #F8CBDC #DCD1F6` plus `#ffffff #f3f3f3 #0d0d0d #0d0e10 #646f79` (dark mode uses `#f3f3f3` at lower alpha for lines and muted text). Text on a pastel is always `#0d0d0d`. Contrast is at least 4.5:1 in both themes.
- Minimal look: few borders, no boxes around every block, no pill badges. Indicators are a small round pastel dot (7px) or a rounded 3px bar (left edge of a row, a note, a detail). Selected tabs and chips get a rounded 2px underline.
- Comfortable for the catalog iframe (about 1053px wide on desktop, 347px on phones): body 16px at line-height 1.65, secondary UI 14px, small labels 13px, code 13.5px, h1 at most 32px (25px on phones), h2 22px, skill names 15.5px, content width 980px. Give it air: 56px between sections (40px on phones), 24px side padding (16px on phones), accordion rows 15px 18px, open rows 14px between parts, code and prompt blocks 14px 16px.
- Skills are one column of accordion rows, never a two-column grid. Open rows grow to their full height: no `max-height`, no `overflow:hidden` on a row or its detail, long lines wrap.
- Never `scrollIntoView` (set `nav.scrollLeft` / `window.scrollTo`), never `backdrop-filter` (even in text). Search debounce 120ms. `.card{content-visibility:auto}`, no content-visibility on sections.
- No em or en dashes in page copy, in any language. Write issue numbers as `isu 445`, never `#445`.
- Page writing: follow `references/COPY.md`. Plain verbs, specific facts from the docs, no AI-slop phrasing (English or Indonesian), no comparison with other owners. Pass `--slop-fail` to `verify.py` on new pages.
- Do not invent commands, harness support, versions, or numbers. Mark unknowns `?` or the locale's "README does not mention" text. Examples carry the locale's `illustrative` label. Cover every shipped skill, even ones the README forgot.

## Verification gate (all must hold)
Opens in `en` and `dark`; the theme toggle reaches `light`; the ID switch changes `<html lang>`, the nav text and the rows, and keeps the row count; contrast AA on every visible text in dark and light; skills in one column; Open all opens every row, the list grows, and nothing inside an open row clips; comfortable type (body 16px, secondary 14px, h1 32px or less, h2 22px, code 13.5px); 0 JS errors and overflowX 0 at 1053x760 and 390x844 (overflowX also at 347px); `--slop-fail` clean; no `{{t:` token; no UI string from the other language inside a language's template; summaries not in the wrong language (each language); no English prose blobs (prompts, explanations, scenario text) in a non-English view; the switch has one button per language; no `untranslated` locale keys (`--allow-untranslated` only for smoke tests); hex allow-list only; no `#banding`; rows equal repo skill count; interactions pass (tool tabs and arrows, both diagrams, search, chips, rows, open-all, picker, every scenario, copy, cheat rows, nav); screenshots reviewed.

## Files
- `scripts/`: `repo_census.py`, `draft_data.py` (census to draft `src/`, takes `--lang`, `--langs`, `--default-lang`, `--single`), `census_diff.py` (update mode), `build.py` (multilingual merge), `verify.py` (`--help`, or `--config verify.config.example.json`), `copy_lint.py` (AI-slop phrases, EN and ID), `hex_check.py` (also the PostToolUse hook in this plugin: warns, never blocks).
- `assets/locales/` (`en.json`, `id.json`: every UI string and every sentence `draft_data.py` writes) and `assets/template/src/` (starter, placeholders; `boot.js` is the language and theme switch) and `assets/template/optional/` (quick-reference demo, only if the repo has concrete values).
- `references/AGENTS.md` (workflow, truth rules, report format), `references/DESIGN.md` (tokens, components), `references/COPY.md` (page writing; credits antislop-copywriting and better-writing).
- Requires `python3`, `git`, and for verify: `pip install --break-system-packages playwright` plus system Chrome at `/usr/bin/google-chrome` (override with `--chrome`).
