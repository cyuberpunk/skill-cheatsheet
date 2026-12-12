---
name: Skill-bundle cheatsheet
description: Tokens and components used on the five skill-bundle cheatsheets. Neutrals and type come from /workspace/pstack-cheatsheet/design/asana-design.md. The five pastels are a hard cap from the original brief. Anti-slop input: /workspace/pstack-cheatsheet/design/design-taste-frontend.md, applied only where this long reference page actually followed it.
source: "Asana DESIGN.md tokens as used in src/head.css.html, plus the five pastels."
---

# DESIGN.md

Pair with `AGENTS.md`. Canonical CSS: `/workspace/emilkowalski-skills-cheatsheet/src/head.css.html` and `extra.css.html`.

## Design read (what we actually built)

A long reference page (any language; UI strings come from `assets/locales`), not a marketing landing page. Calm Asana neutrals, five pastel accents, light mode only. TWK Lausanne stacked to Helvetica Neue. No webfont file is bundled; the stack falls back if Lausanne is not installed.

The anti-slop skill's landing-page rules (dark mode mandatory, 20-word hero, bento cells, generated photos) were not applied. This is a dense cheatsheet with tables, cards, and steppers.

## Neutrals (Asana tokens, as used)

The Asana YAML lists some roles inverted (`text: #ffffff`, `surface: #0d0d0d`). The pages follow the rationale in that file, encoded as:

```css
:root{
  --paper:#ffffff;        /* background */
  --surface:#f3f3f3;      /* secondary zones, card body, search fill */
  --line:#f3f3f3;         /* default borders */
  --ink:#0d0d0d;          /* body text */
  --accent:#0d0e10;       /* table header, toast, focus, primary button hover */
  --primary:#646f79;      /* muted UI text, default chip/button border, nav current */
  --on-primary:#ffffff;   /* text on primary / accent */
  --ink-2:#0d0e10;
  --ink-3:#646f79;
  --line-2:#646f79;       /* stronger border, e.g. see-also chips */
}
```

No `#000000`. No other neutrals.

## Type

```css
--font:"TWK Lausanne","Helvetica Neue",Helvetica,sans-serif;
--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace;
body{font:400 16px/1.5 var(--font)}
h1{font-size:clamp(32px,6vw,54px);font-weight:300;line-height:1.1;letter-spacing:-1.08px}
h2{font-size:clamp(24px,3vw,30px);font-weight:400;line-height:1.2}
h3{font-size:24px;font-weight:500;line-height:1.2}
```

Body stays 16px. Code, skill names, and stepper numerals use `--mono`.

## Radius, spacing, shadow, motion

From the Asana token file, used as:

```css
--r-xs:4px;   /* code, focus ring, small tags */
--r-md:8px;   /* cards, diagram nodes (svg rx=8), table wrap, task rows */
--r-lg:20px;  /* panels, diagrams, tool panel, scenario detail */
--r-pill:64px;/* buttons, chips, nav links, toast, tags */
--shadow-card:rgba(0, 0, 0, 0.15) 0px 2px 8px 0px;
--t1:100ms ease-in-out;
--t2:200ms ease-in-out;
--t3:300ms ease-in-out;
```

Spacing uses the Asana scale `[4, 8, 12, 16, 20, 24, 32, 48, 64, 112]`. Layout: `.wrap{max-width:1120px;margin:0 auto;padding:0 24px}`; sticky nav height 64px; section padding 64px (48px below 640px); footer padding `64px 0 112px`.

Shadow appears on `.card:hover`, `.tool-panel`, and `.cnode:hover .bx` only. Do not transition large shadows on the card list.

## Five pastels (no other colors)

These five, and only these, may appear as color besides the neutrals. Hex grep in `scripts/verify.py` is the gate.

| Slot | Hex | Typical role (labels change per repo) |
| --- | --- | --- |
| `--p-define` / `d` / `mark` | `#FFE8A3` | first group (Rujukan, Define & Plan, …) |
| `--p-build` / `b` / `mark.m2` | `#BCDCF7` | second (Bangun, Build, …) |
| `--p-verify` / `v` / `mark.m3` | `#C3EBD2` | third (Cek & kirim, Verify, …); also copy-done and completed stepper |
| `--p-review` / `r` / `mark.m4` | `#F8CBDC` | fourth (Perawatan, Review, …) |
| `--p-ship` / `s` / `mark.m5` | `#DCD1F6` | fifth (Swift standalone, Ship, …) |

Category dots, card left rails, diagram fills, and highlight marks all use these slots. Invocation badges on later pages: `.invu` uses `--p-define`, `.invm` uses `--p-build`. Matrix pills: `.yes` verify, `.no` paper dashed, `.part` define.

Map the repo's own groups onto these five and state any split or merge on the page (`AGENTS.md`).

Allowed hex set:

`#FFE8A3 #BCDCF7 #C3EBD2 #F8CBDC #DCD1F6 #ffffff #f3f3f3 #0d0d0d #0d0e10 #646f79`

## Emphasis

```css
mark{background:var(--p-define);color:var(--ink);padding:0 4px;border-radius:2px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
mark.m2{background:var(--p-build)}
mark.m3{background:var(--p-verify)}
mark.m4{background:var(--p-review)}
mark.m5{background:var(--p-ship)}
b,strong{font-weight:600}
u{text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:3px;text-decoration-color:var(--ink)}
```

Rotate `mark.m2`–`m5` so a heading is not always yellow. In data strings, `==teks==` becomes `<mark class="mN">` via `md(s, N)`.

## Layout chrome

- `.top` — `position:sticky;top:0;z-index:20;background:var(--paper);height:64px` via `.top .wrap`.
- `.navl` — horizontal link row, `overflow-x:auto`, pill links. Current: `aria-current="true"` → `background:var(--primary);color:var(--on-primary)`. JS sets `nav.scrollLeft`; do not use `scrollIntoView`.
- `:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:var(--r-xs)}`
- Brand mark: five 6×16px ink-bordered bars, one per pastel, no emoji icon font.

```css
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;border:1px solid var(--accent);background:var(--paper);border-radius:var(--r-pill);padding:12px 24px;min-height:48px;font-size:16px;transition:background var(--t1),box-shadow var(--t2),color var(--t1),border-color var(--t1)}
.btn.pri{background:var(--primary);color:var(--on-primary);border-color:var(--primary)}
.copy{border:1px solid var(--primary);background:var(--paper);border-radius:var(--r-pill);padding:8px 16px;min-height:32px}
.copy[data-done="1"]{background:var(--p-verify);border-color:var(--ink)}
```

## Components (real class names)

### Chips and tabs

`.chip` in `.chips`, `.tool-chips`, `#scnTabs`. Selected/pressed uses `aria-pressed` or `aria-selected`.

```css
.chip{display:inline-flex;align-items:center;gap:8px;border:1px solid var(--primary);background:var(--paper);border-radius:var(--r-pill);padding:8px 16px;min-height:32px;font-size:16px}
.chip i{width:12px;height:12px;border-radius:50%;border:1px solid var(--ink)}
.chip[aria-pressed="true"],.chip[aria-selected="true"]{background:var(--primary);color:var(--on-primary)}
.c-d{background:var(--p-define)!important} /* likewise .c-b .c-v .c-r .c-s */
```

Tool panel: `.tool-panel` (radius `--r-lg`, `--shadow-card`), header `.tp-h`, rows `.tp-row` (168px label + 1fr, stacks at 640px).

### Cards

`#grid .card`, opened with `.open`. Left rail `.card-btn::before` is 6px of the category pastel. `.card{content-visibility:auto;contain-intrinsic-size:auto 120px}` — see `AGENTS.md`. Open card spans `grid-column:1/-1`. Output heading uses `<em>contoh ilustrasi</em>`.

```css
.card{border:1px solid var(--line);border-radius:var(--r-md);background:var(--paper);overflow:hidden}
.card:hover{box-shadow:var(--shadow-card)}
.card.open{border-color:var(--ink);grid-column:1/-1}
.card-btn{width:100%;text-align:left;background:none;border:0;padding:16px 16px 16px 20px;display:grid;gap:8px;position:relative}
.card-btn::before{content:"";position:absolute;left:0;top:0;bottom:0;width:6px;border-right:1px solid var(--ink)}
.card-body{display:none;border-top:1px solid var(--line);background:var(--surface);padding:20px;gap:20px;grid-template-columns:1fr 1fr}
.card.open .card-body{display:grid}
```

`.grid` is two columns on desktop, one column below 640px.

### Diagram nodes

Container `.diagram`, SVG `#lifeSvg` / `#shipSvg`, nodes `.svg-node`, readout `.detail`.

```css
.diagram{border:1px solid var(--line);border-radius:var(--r-lg);padding:24px;background:var(--paper);overflow-x:auto}
.diagram svg{display:block;min-width:720px;width:100%;height:auto}
.svg-node.sel rect{stroke-width:3.5}
svg .ttl{font-size:13.5px;font-weight:600}
svg .sub{font-size:11.5px;fill:var(--ink-3)}
svg .edge{fill:none;stroke:var(--ink);stroke-width:1.25}
.detail{margin-top:16px;border:1px solid var(--line);border-radius:var(--r-md);padding:16px 20px;background:var(--surface)}
```

Rects: `stroke="#0d0d0d"`, `stroke-width="1.5"`, `rx="8"`, fill a pastel or `#ffffff`. Optional or side-path nodes use `stroke-dasharray="6 4"`. Edges are cubic paths with a 10×10 ink arrow marker. Style is taken from the brief's references [diagram-design](https://github.com/cathrynlavery/diagram-design) and [archify](https://github.com/tt-a1i/archify): flat 2D, ink stroke, no 3D, no extra hues, labels inside the node (title + subtitle), clickable, caption under a non-sequence row when needed.

Give the SVG enough `viewBox` padding so a selected 3.5px stroke is not clipped. On small screens, keep the 720px min-width and let `.diagram` scroll; reveal `.diagram .hint`.

### Picker and stepper

`.picker` is `minmax(0,5fr) minmax(0,7fr)`. Tasks: `.tasks` / `.task` radio + label, 14px ink disc, checked disc filled with an inner paper ring.

Scenario chain: `.cnode` (32px numeral + `.bx`). Current step: ink-filled numeral, ink-bordered box. Past numeral: `--p-verify`. Vertical ink rule between nodes.

### Tables, toast, search

```css
.tablewrap{border:1px solid var(--ink);border-radius:var(--r-md);overflow-x:auto;min-width:0;max-width:100%;width:100%}
table{border-collapse:collapse;width:100%;font-size:16px;min-width:640px}
thead th{background:var(--accent);color:var(--on-primary);font:500 16px/1.5 var(--font)}
.toast{position:fixed;left:50%;bottom:24px;transform:translate(-50%,16px);background:var(--accent);color:var(--on-primary);padding:8px 16px;border-radius:var(--r-pill);opacity:0;pointer-events:none;transition:opacity var(--t2),transform var(--t2);z-index:50}
.toast.show{opacity:1;transform:translate(-50%,0)}
```

Search: `.search input` on `--surface`, 48px tall. Sticky explorer toolbar: `.toolbar{position:sticky;top:64px;z-index:10}`.

Print: hide `.top`, `.hero`, sections other than `#cheat`, `.noprint`, and `.toast`. Set `table{min-width:0}`.

## Responsive behavior at 390

Verify at 390×844 (CSS breakpoints are 960 and 640). What must hold:

- Page `overflow-x` is 0. Never rely on `overflow-x:hidden` on `html` to hide a min-content bug.
- A grid that contains a table or a 640px-min table must use `minmax(0,1fr)`, not `1fr`. A `1fr` column sizes to the table and stretches the document (this was the Emil 390 overflow: 268px from `.demo-grid` inside `#nilai`).
- `.tablewrap` and `.diagram` scroll internally. `.wrap`, grid children, and `.tp-row > *` have `min-width:0`.
- Below 640px: `.wrap` padding 16px; `.grid` and `.card-body` one column; `.tp-row` one column; `.facts` / `.stats` two columns already at 960, then full width as needed; `.brand span` hidden; `.diagram{padding:16px}` and hint visible.
- Nav may scroll horizontally; labels must still be a single row at 1280 (shorten them if the last item clips).
- Honor `prefers-reduced-motion: reduce` (transitions and demo animations go to 1ms / `scroll-behavior:auto`). Already in `head.css.html`.

## Anti-slop: what we applied

From the attached taste skill, only the items the five pages actually followed:

Do

- Declare the design read (Asana neutrals, five pastels, reference page, chosen language) before building.
- Use a real token file, not a generated palette.
- Keep type to the Lausanne / Helvetica Neue stack. Do not default to Inter.
- Keep motion at 100 / 200 / 300ms `ease-in-out`. Honor reduced motion.
- Animate diagram and demo changes with `transform` and `opacity` when adding a demo (Emil's easing dots move `left`, which is a one-off; prefer `transform` for new demos).
- `:focus-visible` 2px accent ring. Buttons `min-height:48px`.
- Real examples from the repo. No "Jane Doe", no filler verbs (elevate, seamless, unleash), no fake-perfect metrics.
- No neon glow, no glassmorphism, no gradient text, no custom cursor, no `#000`.
- Nav 64px, one line on desktop.

Do not

- Add a sixth color, a purple gradient, or `backdrop-filter`.
- Ship dark mode (the pages are light-only; do not invent a dark theme "to comply" with the taste skill).
- Put `content-visibility` on `section`.
- Use `scrollIntoView`.
- Draw decorative 3D diagrams or div-based fake product screenshots.
- Leave empty bento tiles, or slap an uppercase eyebrow on every section. Section titles are plain language (`Pasang`, `Alur`, `21 skill`).
- Invent install steps or numeric animation values to make the page look fuller.

Pre-flight before calling a page done: tokens match this file, five pastels only, no `scrollIntoView` / `backdrop-filter` strings, card count equals the repo, 1280 and 390 pass `scripts/verify.py`, and a viewport screenshot of the explorer and the diagram has been looked at.

## v2: bilingual, dark default, minimal, comfortable (2026-12-12)
This section wins over older notes above where they differ.
- Themes: `html[data-theme=dark]` (default) and `light`. Tokens: `--paper --surface --line --line-2 --ink --muted --accent`. Dark: paper `#0d0e10`, ink `#f3f3f3`, muted and lines are `#f3f3f3` with alpha. Light: paper `#ffffff`, surface `#f3f3f3`, ink `#0d0d0d`, muted `#646f79`.
- Indicators: `.dot` (7px round, pastel) or a rounded 3px bar (`.card::before`, `.note`, `.detail`, `.layer`). Active tabs and chips: rounded 2px underline. No pill tags, no chunky icons.
- Type (comfort pass, 2026-12-12): 16 / 14 / 13px, body line-height 1.65, code 13.5px at 1.55, h1 up to 32px (25px on phones), h2 22px, h3 16px, skill names 15.5px. Width 980px, side padding 24px (16px on phones), section gap 56px (40px on phones), rows 15px 18px, code and prompt blocks 14px 16px, diagrams 20px block margin. The earlier 14 / 12.5px compact scale read too tight.
- Skills: `#grid.list` is one column. A row: 3px group bar, mono name, dot + group, chevron, one-line purpose (ellipsis while closed, full when open). The detail opens with `display:grid`, never a max-height.
- Diagrams: pastel nodes without stroke (stroke only on hover or selected), white nodes become dashed outlines, arrows in `--line-2`.

