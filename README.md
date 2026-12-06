# skill-cheatsheet

Turn a skill repo into an interactive cheatsheet in the language you ask for (English and Indonesian ship ready, any other language on request). Give your coding agent one repo URL. It scans the repo, builds one offline `index.html`, and tests it in a browser before it says it is done.

Site: https://cheatsheet.cyuber.work (English at `/`, Indonesian at `/id`)

This repo holds two things:

| Path | What |
| --- | --- |
| `plugin/skill-cheatsheet/` | The plugin: 1 skill, 2 agents, 1 PostToolUse hook, 6 Python scripts. Its own README has the full recipe. |
| `src/`, `public/`, `vite.config.ts` | The site at cheatsheet.cyuber.work. Vite+, React 19, TanStack Start (static prerender), Tailwind v4, shadcn/ui on Base UI, Reicon icons. |

## Install the plugin

Claude Code plugin (skill, agents, and hook):

```
/plugin marketplace add cyuberpunk/skill-cheatsheet
/plugin install skill-cheatsheet@skill-cheatsheet
```

Skill and scripts only, with npx skills:

```
npx skills@latest add cyuberpunk/skill-cheatsheet
```

Manual copy:

```
git clone https://github.com/cyuberpunk/skill-cheatsheet
cp -r skill-cheatsheet/plugin/skill-cheatsheet/skills/skill-cheatsheet ~/.claude/skills/
```

Needs `python3` and `git`. The verify step also needs Playwright and system Chrome.

Then ask your agent: `Make a cheatsheet for https://github.com/owner/repo`.

## The site

Pages (English at the root, Indonesian under `/id`):

| English | Indonesian | Content |
| --- | --- | --- |
| `/` | `/id` | home |
| `/catalog` | `/id/catalog` | nine cheatsheets, plus a Meta section (skill-cheatsheet and inisiasi) |
| `/catalog/<owner-skill>` | `/id/catalog/<owner-skill>` | the full cheatsheet in an iframe, with links to the official source |
| `/how-it-work` | `/id/how-it-work` | the full flow: census, draft, build, verify, update mode |
| `/how-it-works` | `/id/how-it-works` | 301 to `/how-it-work` and `/id/how-it-work` |
| `/404` | same | not found page, both languages |

- The seven example cheatsheets inside the iframes were generated in Indonesian. The English detail pages say so. The plugin itself writes in any language.
- Each detail page has "Open full screen" (`/cheatsheets/<slug>/`, new tab) and "Download index.html" (`/cheatsheets/<slug>-download`, saved as `<slug>-cheatsheet.html`). Cloudflare redirects `/cheatsheets/<slug>/index.html` and `/cheatsheets/<slug>.html`, so neither is used for the download.
- In `vp dev` and `vp preview`, `/cheatsheets/<slug>` (no trailing slash) redirects to `/cheatsheets/<slug>/`, and the slash, `index.html`, and `-download` forms return 200. This is the `cheatsheet-assets` plugin in `vite.config.ts`.
- The cheatsheets are unofficial community builds from each owner's public repo. Each detail page links to the official source.
- Light and dark mode. The first visit follows the system setting, the header toggle saves a choice in `localStorage`, and an inline script in `<head>` sets the class before first paint.
- Copy is bilingual. Text lives in the typed dictionaries `src/i18n/en.ts` and `src/i18n/id.ts`, so a missing key fails `pnpm typecheck`. Structural data (numbers, slugs, URLs, colors) is in `src/data.ts` and `src/catalog.ts`.
- Design: five pastels `#FFE8A3 #BCDCF7 #C3EBD2 #F8CBDC #DCD1F6` and five neutrals `#ffffff #f3f3f3 #0d0d0d #0d0e10 #646f79`, mapped to every Tailwind and shadcn theme variable in `src/styles.css`. No backdrop filter, no scroll into view, no em or en dashes.

## Run the site

```bash
pnpm install
vp dev                # http://localhost:3000
vp build              # output in dist/client
vp preview
pnpm run preview:cf   # build, then wrangler dev (Cloudflare locally)
pnpm run typecheck
```

## Deploy

The site is a Cloudflare Workers static assets deploy (no Worker code) on the custom domain `cheatsheet.cyuber.work`, set in `wrangler.jsonc`.

```bash
npx wrangler login     # once
pnpm run deploy:dry    # test without publishing
pnpm run deploy        # vp build && wrangler deploy
```

Use `pnpm run deploy`. Plain `pnpm deploy` is a different built-in pnpm command.

## License

MIT, copyright 2026 yara.
