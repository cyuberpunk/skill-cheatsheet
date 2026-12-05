# skill-cheatsheet

Build an interactive, offline, single-file HTML cheatsheet for any agent-skill repo (a repo that ships `SKILL.md` files), in the language you ask for.

English and Indonesian ship ready (`assets/locales/en.json`, `id.json`). Any other language works too: the agent translates a copy of `en.json` and passes it with `--locale-file`. The language is the one you name in the request, else the one you write in, else English.

The page covers install tabs, a card per shipped part, two diagrams, a task picker, scenarios, and a printable table. A Playwright gate must pass before the page is called done.

## Features

- Census a local path or git URL: skills, commands, agents, hooks, manifests, README install lines, and README-versus-folder gaps
- Draft the page data from the census (`draft_data.py`): mechanical facts are filled, everything else is a `{{TODO-TEXT: ...}}` marker
- Start from a 7-part `src/` template and concatenate it into one `index.html`; every UI string comes from a locale table (`{{t:key}}` tokens filled by `build.py`)
- Update mode: diff a stored `census.json` against a fresh one (`census_diff.py`) and patch only what changed
- Verify the built page in Chrome at 1280x800 and 390x844
- Lint colors and banned patterns (`hex_check.py`), including a non-blocking Claude Code hook
- Optional Claude Code subagents for the census step and the verification step

## What's inside

```
.claude-plugin/plugin.json, marketplace.json   plugin manifests (v0.1.0, MIT, author yara)
LICENSE                                        MIT, Copyright (c) 2026 yara
README.md                                      this file
skills/skill-cheatsheet/
  SKILL.md                                     6-step recipe the agent follows (the diagram splits it into 8 actions)
  references/AGENTS.md                         workflow, truth rules, report format
  references/DESIGN.md                         tokens, five pastels, components
  scripts/repo_census.py                       repo facts as JSON
  scripts/draft_data.py                        census to a draft src/ (TODO-TEXT markers for judgment)
  scripts/census_diff.py                       old census vs new census (update mode)
  scripts/build.py                             concatenates src/ into index.html
  scripts/verify.py                            Playwright gate; CLI args or --config JSON
  scripts/hex_check.py                         palette and banned-pattern check (also the hook)
  assets/template/src/                         starter pages with {{PLACEHOLDERS}}
  assets/template/optional/                    quick-reference demo, only if the repo has concrete values
  verify.config.example.json                   example config for verify.py
agents/repo-reader.md                          census plus a facts sheet; never writes the page
agents/cheatsheet-verifier.md                  runs verify.py and reports pass or fail; never edits
hooks/hooks.json                               PostToolUse (Write|Edit): warns, never blocks
```

There is no `commands/` folder.

## Requirements

- `python3` and `git`
- For verification: `pip install --break-system-packages playwright` and system Chrome at `/usr/bin/google-chrome` (override with `--chrome`)

Do not download a second browser for Playwright. After cloning this repo, run the scripts with `python3`; do not rely on the executable bit.

## Install

**Claude Code plugin** (skill, agents, and hook):

```
/plugin marketplace add cyuberpunk/skill-cheatsheet
/plugin install skill-cheatsheet@skill-cheatsheet
```

For a local checkout: `claude --plugin-dir /path/to/skill-cheatsheet/plugin/skill-cheatsheet`.

**npx skills** (skill only, no agents or hook), from the repo `cyuberpunk/skill-cheatsheet`:

```
npx skills@latest add cyuberpunk/skill-cheatsheet
```

**Manual copy** (Cursor, Codex, or any harness that reads `SKILL.md` folders): copy `skills/skill-cheatsheet/` into that tool's skills directory, for example `~/.claude/skills/`, `.cursor/skills/`, or `~/.codex/skills/`. Agents and the hook are Claude Code only; the skill and scripts work without them.

This README does not document a plugin update command. Re-copy the folder, or re-run the install command, to pull a newer revision. To refresh a finished cheatsheet after its source repo changes, see Update below.

## Quickstart

Tell the agent: `Make a cheatsheet for https://github.com/owner/repo`. The skill runs this 8-action loop (SKILL.md numbers 6 steps; footer facts and the final report are split out here):

1. **Census.** `python3 scripts/repo_census.py <url-or-path> --out <out>/census.json`
   The folder-skill count is the card count for a typical repo. The `repo-reader` subagent can do this step and write a facts sheet.
2. **Footer facts.** Record the latest release tag (or the locale's "no release tag" text), full and short commit hash, commit time in Asia/Jakarta labeled WIB, and the license and copyright as they appear in the repo.
3. **Read.** Open the README and enough `SKILL.md` files to quote real rules. Install methods only as the README states them; otherwise say the README does not mention it. Quote numeric values verbatim. If the repo has none, skip the optional quick-reference section.
4. **Draft.** `python3 scripts/draft_data.py --census <out>/census.json --repo <repo> --out <out> --lang <code>` (add `--locale-file` for a language without a shipped table) writes `<out>/src/` from the template with skill names, quoted descriptions, `disable-model-invocation`, paths, counts, README install lines, version, commit, WIB date, license and a proposed five-color mapping filled in. Everything that needs judgment or prose in the page language is a `{{TODO-TEXT: ...}}` marker. Work through `grep -rn TODO-TEXT <out>/src`; `app.js` needs no edits. Confirm the five categories `d`, `b`, `v`, `r`, `s` (the draft flags a mapping it had to guess) and say on the page how repo groups were split or merged. The command refuses to overwrite an existing `<out>/src`.
5. **Build.** `python3 <out>/src/build.py` fills the UI tokens from `src/locale.json` and writes `<out>/index.html`.
6. **Verify.** `python3 scripts/verify.py --root <out> --cards <N> --search <term> --search-expect <k> --tools <t> --tool-contains "<install cmd>" --life-node <id> --ship-node <id> --lang <code>`
   Fix `src/`, rebuild, and run again until the exit code is 0. The `cheatsheet-verifier` subagent can run this step read-only.
7. **Look.** Open the viewport screenshots in the out folder (`shot-viewport-explorer-*.png`, `shot-viewport-alur-*.png`) and check them by eye. Full-page shots can show blank cards unless the `content-visibility` override in `verify.py` was applied.
8. **Report.** Path, counts and color grouping, commit or the lack of git history, verification numbers, and every `?` or un-rechecked figure.

In a run on `emilkowalski/skills` (21 skill folders, no groups in its README) the template scaffold has 234 placeholders for 5 sample skills; the draft for all 21 folders left 146 `TODO-TEXT` markers. `verify.py` fails while any remain; `--allow-placeholders` is only for testing that a draft renders.

`python3 scripts/hex_check.py FILE --strict` is the quick lint. `verify.py --help` lists every flag; `--config verify.config.example.json` is supported.

## Update

A cheatsheet folder keeps `census.json` (the baseline) and its footer carries `data-commit`. When the source repo moves on:

1. `python3 scripts/repo_census.py <repo> --out /tmp/new-census.json`
2. `python3 scripts/census_diff.py <out>/census.json /tmp/new-census.json` (the second argument can also be a repo path or git URL; `--json` for machine output). It lists skills added, removed and renamed, changed descriptions, `disable-model-invocation` and other frontmatter, commands, agents, hooks, README install lines, manifest fields, and version or commit. Exit 0 means nothing changed, 1 means something did, 2 means an error.
3. Patch only the named cards and data (including `CHEAT`, scenarios, counts and the footer), copy the new census over `<out>/census.json`, rebuild, re-run `verify.py` with the new `--cards`, look at the screenshots, and report the diff.

## Agents and hook

- **repo-reader** (tools: Read, Grep, Glob, Bash): shallow-clones a URL if needed, runs `repo_census.py`, confirms the README, and writes `facts.md`; in update mode it also runs `census_diff.py` and lists the changes first. It never writes cheatsheet HTML and never installs anything.
- **cheatsheet-verifier** (tools: Read, Bash): runs `verify.py` and `hex_check.py`, looks at the viewport screenshots, and reports pass or fail with numbers. It never edits the page and must not relax arguments to get a pass.
- **Hook** (`hooks/hooks.json`, PostToolUse, matcher `Write|Edit`): runs `hex_check.py --hook` with a 15 second timeout. It only reacts to a cheatsheet `index.html` (has `id="grid"` and `id="toolChips"`) or a `src/` part that sits next to `build.py` and `head.css.html`. It prints a non-blocking `systemMessage` and always exits 0. It never blocks a write and never edits files.

Agents and the hook ship only as a Claude Code plugin. A skill-only install does not include them.

## Verification gate

`verify.py` exits 0 on PASS and 1 on FAIL. It writes `verify-out.json` and screenshots. All of the following must hold:

- 0 JS errors at 1280x800 and 390x844, including after interactions
- `overflowX` is 0 before and after the scroll test
- Hex values in the HTML are only `#FFE8A3 #BCDCF7 #C3EBD2 #F8CBDC #DCD1F6` plus `#ffffff #f3f3f3 #0d0d0d #0d0e10 #646f79`
- No `scrollIntoView`, no `backdrop-filter`, no em or en dashes in page copy
- `#grid .card` count equals `--cards` (for a typical repo, the SKILL.md folder count)
- rAF scroll frame-time median about 16.7ms (script default cap 18.5ms)
- Interactions pass: tool tabs and arrow keys, both diagrams, search, chips, card, open-all, picker, every scenario, copy, cheat rows, nav
- Viewport screenshots reviewed by eye

The script assumes the template element IDs (`#grid`, `#toolChips`, `#lifeSvg`, `#shipSvg`, `#scnTabs`, and the locale's `illustrative` label). A page that does not use this template will not pass.

Launch, as in the script: `chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])`.

## Design rules

Page copy is in the chosen language. Emphasis uses highlight, bold, and underline. Card examples carry the locale's `illustrative` label (`illustrative example`, `contoh ilustrasi`). Write issue numbers as `isu 445`, never `#445` (that string is a hex false positive). Do not invent install commands, harness support, versions, or numbers; write `?` or the locale's "README does not mention" text.

Colors are the ten hex values listed above, and no others. Search input is debounced by 120ms. Cards use `content-visibility: auto` with `contain-intrinsic-size: auto 120px`; do not put `content-visibility` on `section`. Navigation uses `nav.scrollLeft` and `window.scrollTo`, not `scrollIntoView`.

Full workflow and truth rules: [`references/AGENTS.md`](skills/skill-cheatsheet/references/AGENTS.md). Tokens and components: [`references/DESIGN.md`](skills/skill-cheatsheet/references/DESIGN.md).

## Examples

These six cheatsheets were built with this design (the first five predate the packaged kit; `skill-cheatsheet` was the first dogfood run of the kit itself):

- [pstack](https://github.com/cursor/plugins/tree/main/pstack) (Lauren Tan / poteto; lives in the Cursor plugins repo)
- [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills)
- [mattpocock/skills](https://github.com/mattpocock/skills)
- [obra/superpowers](https://github.com/obra/superpowers)
- [emilkowalski/skills](https://github.com/emilkowalski/skills)
- [cyuberpunk/skill-cheatsheet](https://github.com/cyuberpunk/skill-cheatsheet) (this plugin)

This kit does not vendor those pages. They are shown, with links to each official source, at https://cheatsheet.cyuber.work/catalog.

## Known limitations

- `claude plugin validate` passes for the plugin and for the marketplace manifest (Claude Code 2.1.332). It warns that no icon is set.
- `verify.py` assumes the template IDs listed above.
- Archives made with Python's `zipfile` drop the executable bit. Invoke scripts with `python3`.
- The author field in `plugin.json` is `yara`. `homepage` is https://cheatsheet.cyuber.work and `repository` is https://github.com/cyuberpunk/skill-cheatsheet.
- `draft_data.py` guesses the five-color grouping and the `inv`, `cmd`, `x` text mechanically; install lines are read only from README code fences. It draws no flow arrows and one sample task and scenario. Review the result as a draft.

## License

[MIT](LICENSE). Copyright (c) 2026 yara.
