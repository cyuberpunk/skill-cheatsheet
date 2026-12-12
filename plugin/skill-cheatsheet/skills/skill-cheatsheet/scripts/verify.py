#!/usr/bin/env python3
"""Cheatsheet verification gate. Never modifies index.html.

Usage:
  python3 verify.py --root /workspace/<repo>-cheatsheet --cards 21 [--search sonner] [--lang id] [--config verify.config.json]

Arguments (the CLI overrides the JSON config; config keys use the same names with underscores):
  --root DIR            folder holding index.html (required); src/locale.json beside it is used when present
  --cards N             number of skills in the repo (required; equals SK.length)
  --lang CODE           expected page language; must equal <html lang> (default: src/locale.json lang if present)
  --search TERM         search test keyword (default: first skill name)
  --search-expect N     expected result count (optional)
  --cheat-rows N        expected cheat table rows (default = --cards; 0 = skip)
  --scenarios N         expected number of scenarios (optional)
  --tools N             expected number of install tabs (optional)
  --tool-contains TXT   text that must appear in the 2nd tool tab panel (optional)
  --life-node ID        data-id of the #lifeSvg node to click (default: first node)
  --ship-node ID        data-id of the #shipSvg node to click (default: first node)
  --max-median MS       scroll frame median limit (default 18.5; target about 16.7)
  --out DIR             where screenshots and verify-out.json go (default = --root)
  --allow-placeholders  pass even with {{PLACEHOLDER}} left (to test the template)
  --chrome PATH         default /usr/bin/google-chrome
  --slop-fail           fail when copy_lint.py finds an AI-slop phrase (default: record hits only)
  --allow-untranslated  smoke tests only: pass a language drafted from English (untranslated locale keys, English prose)

Gate: 0 JS errors at 1280x800 and 390x844 (also after interactions), overflowX 0, hex only from the allow-list,
no scrollIntoView/backdrop-filter, card count = --cards, frame median <= --max-median, every interaction passes.
Language: <html lang> equals the chosen language, no {{t:key}} token left, no UI string from another shipped locale
table in the page, and the agent-written card summaries are not mostly in the wrong language (en/id heuristic).
Sourced-flow budgets: a #alur flow section; single-skill pages have 5 flow nodes and 6 to 10 scenarios;
multi-skill pages have 4 to 6 flow nodes and 3 to 5 scenarios; each closed card shows at most one example prompt
and stays within the visible-text cap; extra examples are in the collapsed card body (up to 3 multi, 6 single);
every extracted example and flow node cites a source file path.
Bilingual and theme gate (v2): the page mounts in --lang (default: first of src/langs.json, en) and in dark theme;
the EN/ID switch changes <html lang> and the visible text, every language keeps --cards rows, the theme switch
reaches light, and text contrast is at least 4.5:1 (3:1 for large text) in dark and light. Skills are one column
of accordion rows; opening every row grows the list and no open row or its children clip content
(scrollHeight <= clientHeight with overflow hidden). Comfortable type: body 15.5-16.5px, h1 <= 34px, h2 20-24px, code 13-14.5px, row summary 13.5-14.5px.
Viewports: 1053x760 (the catalog iframe on desktop), 390x844, and an overflow check at 347px (iframe on a phone).
Exit 0 on PASS, 1 on FAIL. Requires: pip install --break-system-packages playwright; system Chrome.
"""
import argparse, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hex_check import analyze  # noqa: E402
from copy_lint import lint_html  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--root', required=False)
ap.add_argument('--config')
ap.add_argument('--lang')
ap.add_argument('--cards', type=int)
ap.add_argument('--search')
ap.add_argument('--search-expect', type=int)
ap.add_argument('--cheat-rows', type=int)
ap.add_argument('--scenarios', type=int)
ap.add_argument('--tools', type=int)
ap.add_argument('--tool-contains')
ap.add_argument('--life-node')
ap.add_argument('--ship-node')
ap.add_argument('--max-median', type=float)
ap.add_argument('--out')
ap.add_argument('--allow-placeholders', action='store_true')
ap.add_argument('--chrome')
ap.add_argument('--slop-fail', action='store_true')
ap.add_argument('--allow-untranslated', action='store_true')
args = ap.parse_args()
cfg = {}
if args.config:
    cfg = json.loads(Path(args.config).read_text(encoding='utf8'))


def opt(name, default=None):
    v = getattr(args, name)
    if v is not None and v is not False:
        return v
    return cfg.get(name, default)


ROOT = opt('root')
CARDS = opt('cards')
if not ROOT or CARDS is None:
    sys.exit('--root and --cards are required (or set them in the JSON config). See --help.')
ROOT = Path(ROOT)
OUT = Path(opt('out') or ROOT)
OUT.mkdir(parents=True, exist_ok=True)
CHROME = opt('chrome', '/usr/bin/google-chrome')
MAX_MEDIAN = float(opt('max_median', 18.5))
html = (ROOT / 'index.html').read_text(encoding='utf8')
URL = (ROOT / 'index.html').resolve().as_uri()

static = analyze(html)
fails = []

# ---- language: expected table, html lang, leftovers, stray strings from other shipped locales
LOCALES = Path(__file__).resolve().parent.parent / 'assets' / 'locales'
loc_file = ROOT / 'src' / 'locale.json'
loc = json.loads(loc_file.read_text(encoding='utf8')) if loc_file.exists() else {}
PAGE_LANGS = re.findall(r'<template id="L-([A-Za-z-]+)">', re.sub(r'<!--[\s\S]*?-->', '', html))
LOCS = {}
for _l in PAGE_LANGS:
    _f = ROOT / 'src' / _l / 'locale.json'
    if _f.exists():
        LOCS[_l] = json.loads(_f.read_text(encoding='utf8'))
if PAGE_LANGS and not loc:
    loc = LOCS.get(PAGE_LANGS[0], {})
LANG = opt('lang') or (PAGE_LANGS[0] if PAGE_LANGS else loc.get('lang'))
m_lang = re.search(r'<html[^>]*\blang="([^"]*)"', html)
HTML_LANG = m_lang.group(1) if m_lang else ''
if loc.get('strings'):
    STR = loc['strings']
else:
    shipped = LOCALES / ((LANG or HTML_LANG or 'en').split('-')[0] + '.json')
    STR = json.loads(shipped.read_text(encoding='utf8')) if shipped.exists() else json.loads((LOCALES / 'en.json').read_text(encoding='utf8'))
BASE = (LANG or HTML_LANG or 'en').split('-')[0].lower()


def frags(v):
    """Tag-free, placeholder-free pieces of a locale value, long enough to be a reliable leak signal."""
    return [p.strip() for p in re.split(r'<[^>]*>|\{[^}]*\}|["\u201c\u201d]', v) if len(p.strip()) >= 6]


def chrome_text(code=None):
    """The page chrome only: markup and app.js, without <style>, comments, and the data block (data1-3.js), because the data holds
    agent-written copy and text quoted from the repo, which may legitimately be in another language."""
    t = re.sub(r'<style[\s\S]*?</style>|<!--[\s\S]*?-->', '', html)
    if code:
        tm = re.search(r'<template id="L-%s">([\s\S]*?)</template>' % re.escape(code), t)
        sm = re.search(r'<script id="app-%s">([\s\S]*?)</' 'script>' % re.escape(code), t)
        js = sm.group(1) if sm else ''
        a, b = js.find('"use strict";'), js.find('/* ===== Util ===== */')
        js = js[:a] + js[b:] if 0 <= a < b else js
        return (tm.group(1) if tm else '') + js
    a, b = t.find('"use strict";'), t.find('/* ===== Util ===== */')
    return t[:a] + t[b:] if 0 <= a < b else t


def stray_strings(code=None, base=None, mine_tab=None):
    out = []
    base = base or BASE
    mine_tab = mine_tab or STR
    scan = chrome_text(code)
    for f in sorted(LOCALES.glob('*.json')):
        if f.stem == base:
            continue
        other = json.loads(f.read_text(encoding='utf8'))
        for k, v in other.items():
            if k.startswith('_') or k.startswith('d_') or not isinstance(v, str) or v == mine_tab.get(k):
                continue
            for fr in frags(v):
                if re.search(r'(?<![A-Za-z])' + re.escape(fr) + r'(?![A-Za-z])', scan) and not any(fr in mine for mine in mine_tab.values() if isinstance(mine, str)):
                    out.append('%s:%s' % (f.stem, k))
                    break
    return out


STOP = {
    'en': {'the', 'and', 'for', 'with', 'this', 'that', 'you', 'your', 'are', 'from', 'when', 'before', 'after', 'into', 'then', 'each'},
    'id': {'yang', 'dan', 'untuk', 'dengan', 'tidak', 'atau', 'dari', 'ini', 'itu', 'pada', 'adalah', 'kamu', 'sebelum', 'setelah', 'saat', 'tiap'},
}


def wrong_language(texts, base=None):
    """True when the summaries lean to the other of en/id: at least 4 foreign stopwords and more than native ones."""
    base = base or BASE
    if base not in STOP:
        return None
    words = re.findall(r"[a-zA-Z']+", ' '.join(texts).lower())
    native = sum(1 for w in words if w in STOP[base])
    foreign = sum(1 for w in words if any(w in STOP[o] for o in STOP if o != base))
    return (foreign, native) if foreign >= 4 and foreign > native else None


def need(cond, msg):
    if not cond:
        fails.append(msg)


need(not static['hex_not_allowed'], 'colors outside the allow-list: %s' % static['hex_not_allowed'])
need(static['scrollIntoView'] == 0, 'scrollIntoView appears %d times' % static['scrollIntoView'])
need(static['backdrop_filter'] == 0, 'backdrop-filter appears %d times' % static['backdrop_filter'])
need(static['content_visibility_on_section'] == 0, 'content-visibility on a section')
if not opt('allow_placeholders'):
    need(static['placeholders_left'] == 0, '%d {{PLACEHOLDER}} left' % static['placeholders_left'])
need('{{t:' not in html, 'unfilled {{t:key}} UI-string token in index.html (run build.py with a complete src/locale.json)')
need(bool(HTML_LANG), '<html> has no lang attribute')
if LANG:
    need(HTML_LANG.lower() == LANG.lower(), '<html lang="%s"> does not match the chosen language %s' % (HTML_LANG, LANG))
if PAGE_LANGS:
    stray = []
    for _l in PAGE_LANGS:
        _tab = (LOCS.get(_l) or {}).get('strings') or STR
        stray += ['%s page: %s' % (_l, x) for x in stray_strings(_l, _l.split('-')[0].lower(), _tab)]
else:
    stray = stray_strings()
need(not stray, 'UI strings from another language left in the page: %s' % ', '.join(stray[:6]))
res = {'static': static, 'lang': HTML_LANG, 'stray_strings': stray}


def overflow_x(page):
    return page.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth')


def raf_scroll(page):
    return page.evaluate('''() => new Promise(resolve => {
      const times = []; let last = performance.now(); let y = 0;
      const max = Math.max(0, document.documentElement.scrollHeight - innerHeight);
      function step(t){
        times.push(t - last); last = t; y += 80; scrollTo(0, y);
        if (y < max) requestAnimationFrame(step);
        else {
          times.sort((a,b)=>a-b);
          resolve({median:+times[Math.floor(times.length/2)].toFixed(1), p95:+times[Math.floor(times.length*0.95)].toFixed(1), max:+Math.max(...times).toFixed(1), n:times.length});
        }
      }
      requestAnimationFrame(step);
    })''')


def count(pg, sel):
    return pg.evaluate('(s)=>document.querySelectorAll(s).length', sel)


def interactions(pg, first_skill):
    i = {}
    i['mode'] = pg.evaluate('(()=>{try{return typeof MODE==="undefined"?"multi-skill":MODE;}catch(e){return "multi-skill";}})()')
    i['stray_code'] = pg.evaluate('(()=>{const s=document.body.innerText;return /innerHTML|\\.join\\(|function\\s*\\(/.test(s);})()')
    i['opts_filled'] = pg.evaluate('(()=>{const a=document.getElementById("optsFlags"),b=document.getElementById("optsEdges");return [a?a.innerHTML.length:-1,b?b.innerHTML.length:-1];})()')
    i['closed_cards'] = pg.evaluate('''() => [...document.querySelectorAll("#grid .card")].map(c => {
      const d = ((c.querySelector(".d")||{}).textContent || "").trim();
      const prompts = [...c.querySelectorAll(":scope > .card-prompt pre")].map(p => p.textContent);
      const extras = c.querySelectorAll(".card-body .ex-extra").length;
      return {d: d.length, prompts: prompts.length, extras: extras, vis: d.length + prompts.join("").length};
    })''')
    # --- tab pasang
    n_tools = count(pg, '#toolChips .chip')
    i['tools'] = n_tools
    if n_tools > 1:
        pg.click('#toolChips .chip:nth-child(2)')
        i['tool_second'] = pg.inner_text('#toolPanel .tp-h h3')
        tc = opt('tool_contains')
        if tc:
            i['tool_contains_ok'] = tc in pg.inner_text('#toolPanel')
        pg.click('#toolChips .chip:nth-child(1)')
        pg.focus('#toolChips .chip[aria-selected="true"]')
        pg.keyboard.press('ArrowRight')
        i['tool_arrow'] = pg.inner_text('#toolPanel .tp-h h3')
        i['tool_arrow_moved'] = i['tool_arrow'] == i['tool_second']
    i['matrix_rows'] = count(pg, '#matrixBody tr')
    # --- diagram
    for key, svg, det, node in (('life', '#lifeSvg', '#lifeDetail', opt('life_node')), ('ship', '#shipSvg', '#shipDetail', opt('ship_node'))):
        nodes = pg.evaluate('(s)=>[...document.querySelectorAll(s+" .svg-node")].map(n=>n.dataset.id)', svg)
        i[key + '_nodes'] = len(nodes)
        i[key + '_diagram'] = pg.evaluate(DIAG_JS, svg)
        target = node or (nodes[0] if nodes else None)
        if target:
            pg.click('%s .svg-node[data-id="%s"]' % (svg, target))
            i[key + '_detail'] = pg.inner_text(det)[:60]
            i[key + '_detail_ok'] = len(pg.inner_text(det).strip()) > 0
    # --- pencarian dan chip
    term = opt('search') or first_skill
    pg.fill('#q', term)
    pg.wait_for_timeout(300)
    i['search_term'] = term
    i['search_count'] = pg.inner_text('#resCount')
    shown = count(pg, '#grid .card')
    i['search_cards'] = shown
    if opt('search_expect') is not None:
        i['search_expect_ok'] = shown == int(opt('search_expect'))
    else:
        i['search_expect_ok'] = shown >= 1
    pg.fill('#q', '')
    pg.wait_for_timeout(200)
    chips = pg.evaluate('(s)=>[...document.querySelectorAll(s)].map(c=>({all:c.dataset.c==="all",n:+(c.querySelector(".n")||{}).textContent}))', '#chips .chip')
    chip_ok = True
    total_cats = 0
    for k, c in enumerate(chips):
        pg.click('#chips .chip:nth-child(%d)' % (k + 1))
        pg.wait_for_timeout(80)
        if count(pg, '#grid .card') != c['n']:
            chip_ok = False
        if not c['all']:
            total_cats += c['n']
    i['chips'] = len(chips)
    i['chips_match_counts'] = chip_ok
    i['chips_sum_equals_total'] = total_cats == CARDS
    pg.click('#chips .chip:nth-child(1)')
    pg.wait_for_timeout(100)
    # --- kartu
    pg.click('#grid .card:nth-child(1) .card-btn')
    i['card_open'] = pg.evaluate('document.querySelector("#grid .card").classList.contains("open")')
    i['out_label'] = pg.evaluate('(()=>{const e=document.querySelector("#grid .card.open em");return e?e.textContent.trim():""})()')
    already = count(pg, '#grid .card.open')
    if already == CARDS:
        i['open_all'] = already
        pg.click('#toggleAll')
        i['close_all'] = count(pg, '#grid .card.open')
    else:
        pg.click('#toggleAll')
        i['open_all'] = count(pg, '#grid .card.open')
        pg.click('#toggleAll')
        i['close_all'] = count(pg, '#grid .card.open')
    # --- pemilih
    ntask = count(pg, '#tasks .task')
    i['tasks'] = ntask
    picker_ok = ntask > 0
    for k in range(ntask):
        pg.click('#tasks .task:nth-child(%d) label' % (k + 1))
        if count(pg, '#rec .seq li') < 1 or not pg.inner_text('#rec h3').strip():
            picker_ok = False
    i['picker_ok'] = picker_ok
    if ntask:
        pg.click('#rec .seq .sk >> nth=0')
        pg.wait_for_timeout(700)
        i['picker_goto_open'] = count(pg, '#grid .card.open')
    # --- skenario
    nscn = count(pg, '#scnTabs .chip')
    i['scn_count'] = nscn
    scn_ok = nscn > 0
    for k in range(nscn):
        pg.click('#scnTabs .chip:nth-child(%d)' % (k + 1))
        n = count(pg, '#scnChain .cnode')
        for _ in range(n - 1):
            pg.click('#scnNext')
        txt = pg.inner_text('#scnCnt')
        i['scn%d' % (k + 1)] = [n, txt]
        if txt != STR['step_cnt'].replace('{i}', str(n)).replace('{n}', str(n)):
            scn_ok = False
    i['scn_ok'] = scn_ok
    # --- salin
    pg.context.grant_permissions(['clipboard-read', 'clipboard-write'])
    pg.click('#scnDetail .copy')
    pg.wait_for_timeout(200)
    i['copy_btn'] = pg.inner_text('#scnDetail .copy')
    # --- cheat + nav
    i['cheat_rows'] = count(pg, '#cheatBody tr')
    i['legend_items'] = count(pg, '#legend > span')
    pg.evaluate('window.scrollTo({top:document.getElementById("alur").getBoundingClientRect().top+scrollY-80,behavior:"instant"})')
    pg.wait_for_timeout(300)
    i['nav_current'] = pg.evaluate('(document.querySelector(".navl a[aria-current=true]")||{}).textContent')
    return i



TEXTS_JS = """() => {
  const out=[];const add=v=>{if(Array.isArray(v))v.forEach(add);else if(v&&typeof v==='string')out.push(v);};
  (window.SK||[]).forEach(s=>{add([s.d,s.t,s.i,s.o]);(s.ex||[]).forEach(e=>add([e.i,e.o]));(s.opts||[]).forEach(o=>add(o.d));(s.edges||[]).forEach(e=>add([e.t,e.d]));});
  (window.TASKS||[]).forEach(t=>{add([t.l,t.p]);(t.steps||[]).forEach(x=>add(x.w));});
  (window.SCN||[]).forEach(c=>{add([c.t,c.out]);(c.steps||[]).forEach(x=>add([x.a,x.p,x.d,x.o]));});
  (window.CHEAT||[]).forEach(r=>add([r[1],r[3]]));(window.LIFE||[]).forEach(n=>add([n.t,n.d]));
  (window.OPTS||[]).forEach(o=>add(o.d));(window.EDGES||[]).forEach(e=>add([e.t,e.d]));
  document.querySelectorAll('#app h1,#app .lead,#app .steps li>b,#app .steps pre').forEach(e=>add(e.textContent));
  return out;
}"""

EN_STOP = {'the', 'and', 'for', 'with', 'this', 'that', 'you', 'your', 'are', 'from', 'when', 'before', 'after', 'into', 'then',
           'each', 'is', 'it', 'to', 'of', 'a', 'an', 'in', 'on', 'or', 'not', 'be', 'by', 'as', 'does', 'its', 'which', 'will', 'should'}


def english_blobs(texts, base):
    """Prose in a non-English view that is still English: 4+ English function words and clearly more than native ones.
    Inline code, paths and flags are ignored; a quoted English sentence still counts (that was the bug)."""
    if base == 'en':
        return []
    out = []
    for t in texts:
        s2 = re.sub(r'`[^`]*`|\S+\.(?:md|js|json|py|sh|html|css)\b|--?[\w-]+|/[\w:./-]+', ' ', t)
        words = re.findall(r"[A-Za-z']+", s2.lower())
        en_n = sum(1 for w in words if w in EN_STOP)
        nat = sum(1 for w in words if w in STOP.get(base, set()))
        if en_n >= 4 and en_n > 1.5 * nat:
            out.append(t[:90])
    return out


DIAG_JS = """(sel) => {
  const svg=document.querySelector(sel); if(!svg) return null;
  const vb=svg.viewBox.baseVal, sr=svg.getBoundingClientRect(), box=svg.parentElement;
  const k=sr.width/(vb.width||1);
  const out={viewBox:svg.getAttribute('viewBox'), scale:+k.toFixed(3), nodes:0, clipped:[], dead:{}};
  const ink=3; // half of the 2.5px focus stroke, plus a little
  let top=1e9, bot=-1e9, left=1e9, right=-1e9;
  svg.querySelectorAll('.svg-node rect, svg text, .edge').forEach(el=>{
    const b=el.getBBox(); const x1=b.x-ink, y1=b.y-ink, x2=b.x+b.width+ink, y2=b.y+b.height+ink;
    if(el.matches('.svg-node rect')) out.nodes++;
    top=Math.min(top,b.y); bot=Math.max(bot,b.y+b.height); left=Math.min(left,b.x); right=Math.max(right,b.x+b.width);
    if(x1<vb.x-0.5||y1<vb.y-0.5||x2>vb.x+vb.width+0.5||y2>vb.y+vb.height+0.5) out.clipped.push('viewBox:'+(el.dataset.id||el.textContent||el.getAttribute('class')));
    const r=el.getBoundingClientRect(), br=box.getBoundingClientRect();
    if(r.top<sr.top-1||r.bottom>sr.bottom+1||r.left<sr.left-1||r.right>sr.right+1) out.clipped.push('svg:'+(el.textContent||el.getAttribute('class')));
    if(r.top<br.top-1||r.bottom>br.bottom+1) out.clipped.push('container-y');
    // horizontally the container may scroll; the element must be reachable by scrolling
    if(r.left-br.left+box.scrollLeft<-1||r.right-br.left+box.scrollLeft>box.scrollWidth+1) out.clipped.push('container-x');
  });
  out.dead={above:Math.round(top-vb.y), below:Math.round(vb.y+vb.height-bot), left:Math.round(left-vb.x), right:Math.round(vb.x+vb.width-right)};
  out.svgH=Math.round(sr.height);
  return out;
}"""

CONTRAST_JS = """() => {
  const p=c=>{const m=c.match(/[\\d.]+/g)||[0,0,0];return [+m[0],+m[1],+m[2],m.length>3?+m[3]:1];};
  const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4);};
  const lum=c=>.2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2]);
  const blend=(t,b)=>[0,1,2].map(i=>t[i]*t[3]+b[i]*(1-t[3]));
  function bg(el){const L=[];let e=el;while(e&&e.nodeType===1){const c=p(getComputedStyle(e).backgroundColor);if(c[3]>0)L.push(c);if(c[3]>=1)break;e=e.parentElement;}
    let b=[255,255,255];for(let i=L.length-1;i>=0;i--)b=blend(L[i],b);return b;}
  const bad=[];let n=0;
  for(const el of document.querySelectorAll('#app *')){
    if(el.closest('svg,.sr,[hidden]')||el.disabled)continue;
    if(![...el.childNodes].some(x=>x.nodeType===3&&x.textContent.trim()))continue;
    const r=el.getClientRects();if(!r.length)continue;const cs=getComputedStyle(el);if(cs.visibility==='hidden'||+cs.opacity===0)continue;
    const b=bg(el),fg=blend(p(cs.color),b);const a=lum(fg),c=lum(b);const ratio=(Math.max(a,c)+.05)/(Math.min(a,c)+.05);
    const size=parseFloat(cs.fontSize),big=size>=24||(size>=18.66&&+cs.fontWeight>=700);n++;
    if(ratio<(big?3:4.5))bad.push(el.tagName.toLowerCase()+'.'+(el.className&&el.className.baseVal===undefined?el.className:'')+' '+ratio.toFixed(2)+' "'+el.textContent.trim().slice(0,30)+'"');
  }
  return {checked:n,bad:bad.slice(0,10),nbad:bad.length};
}"""

LAYOUT_JS = """() => {
  const g=document.getElementById('grid'),cards=[...g.querySelectorAll('.card')];
  const lefts=new Set(cards.map(c=>Math.round(c.getBoundingClientRect().left))),widths=new Set(cards.map(c=>Math.round(c.getBoundingClientRect().width)));
  const cs=getComputedStyle(g);const cols=cs.display.includes('grid')?cs.gridTemplateColumns.split(' ').length:1;
  const px=s=>parseFloat(getComputedStyle(document.querySelector(s)||document.body).fontSize);
  return {single:lefts.size<=1&&widths.size<=1&&cols<=1&&(cs.display!=='flex'||cs.flexDirection==='column'),cols:cols,lefts:lefts.size,
    font:{body:px('body'),h1:px('h1'),h2:px('h2'),d:px('#grid .card .d'),pre:px('.cmd pre'),nm:px('#grid .card .nm')}};
}"""

CLIP_JS = """() => {
  const cards=[...document.querySelectorAll('#grid .card')];const out=[];
  for(const c of cards){
    const body=c.querySelector('.card-body');if(!c.classList.contains('open')||!body){out.push(c.id+' not open');continue;}
    if(body.getBoundingClientRect().height<4)out.push(c.id+' body empty');
    for(const el of [c,body,...body.querySelectorAll('*')]){
      const cs=getComputedStyle(el);const hid=/hidden|clip/.test(cs.overflowY+cs.overflowX);
      if(hid&&(el.scrollHeight>el.clientHeight+1||el.scrollWidth>el.clientWidth+1))out.push(c.id+' clips at '+el.tagName.toLowerCase()+'.'+el.className);
      if(/^\\d/.test(cs.maxHeight)&&el.scrollHeight>el.clientHeight+1)out.push(c.id+' max-height cut at '+el.tagName.toLowerCase());
    }
  }
  return out.slice(0,10);
}"""


def v2_checks(pg, name):
    v = {}
    v['default_theme'] = pg.evaluate('document.documentElement.dataset.theme')
    v['default_lang'] = pg.evaluate('document.documentElement.lang')
    pg.evaluate('scrollTo(0,0)')
    pg.wait_for_timeout(150)
    if name == 'desktop':
        pg.screenshot(path=str(OUT / 'shot-desktop-dark.png'))
    lay = pg.evaluate(LAYOUT_JS)
    v['layout'] = lay
    closed_h = pg.evaluate('document.getElementById("grid").getBoundingClientRect().height')
    if pg.inner_text('#toggleAll').strip() != STR['toggle_open']:
        pg.click('#toggleAll')
    pg.click('#toggleAll')
    pg.wait_for_timeout(150)
    v['open_rows'] = count(pg, '#grid .card.open')
    v['grew'] = pg.evaluate('document.getElementById("grid").getBoundingClientRect().height') > closed_h
    pg.add_style_tag(content='.card{content-visibility:visible!important}')
    v['clip'] = pg.evaluate(CLIP_JS)
    v['contrast_dark'] = pg.evaluate(CONTRAST_JS)
    if name == 'desktop':
        pg.evaluate('window.scrollTo({top:document.getElementById("grid").getBoundingClientRect().top+scrollY-60,behavior:"instant"})')
        pg.wait_for_timeout(150)
        pg.screenshot(path=str(OUT / 'shot-desktop-accordion.png'))
    pg.click('[data-set-theme="light"]')
    pg.wait_for_timeout(150)
    v['light_theme'] = pg.evaluate('document.documentElement.dataset.theme')
    pg.add_style_tag(content='.card{content-visibility:visible!important}')
    v['contrast_light'] = pg.evaluate(CONTRAST_JS)
    pg.evaluate('scrollTo(0,0)')
    pg.wait_for_timeout(150)
    pg.screenshot(path=str(OUT / ('shot-%s-light.png' % name)))
    pg.click('[data-set-theme="dark"]')
    langs = PAGE_LANGS or [LANG]
    v['switch_buttons'] = count(pg, '[data-lang-switch] button') if PAGE_LANGS else len(langs)
    v['langs'] = {}
    v['english_blobs'] = {langs[0]: english_blobs(pg.evaluate(TEXTS_JS), langs[0].split('-')[0].lower())}
    nav0 = pg.inner_text('.navl')
    for l in langs[1:]:
        pg.click('[data-set-lang="%s"]' % l)
        pg.wait_for_timeout(250)
        pg.evaluate('scrollTo(0,0)')
        pg.wait_for_timeout(150)
        texts = pg.evaluate('SK.map(function(s){return s.d}).concat(TASKS.map(function(t){return t.l}),CHEAT.map(function(r){return r[1]+" "+r[3]}))')
        v['langs'][l] = {'html_lang': pg.evaluate('document.documentElement.lang'), 'cards': count(pg, '#grid .card'),
                         'nav_changed': pg.inner_text('.navl') != nav0, 'theme': pg.evaluate('document.documentElement.dataset.theme'),
                         'overflowX': overflow_x(pg), 'wrong_language': wrong_language(texts, l.split('-')[0].lower())}
        v['english_blobs'][l] = english_blobs(pg.evaluate(TEXTS_JS), l.split('-')[0].lower())
        pg.screenshot(path=str(OUT / ('shot-%s-%s.png' % (name, l))))
        pg.click('#grid .card:nth-child(1) .card-btn')
        v['langs'][l]['row_opens'] = pg.evaluate('document.querySelector("#grid .card").classList.contains("open")')
        pg.click('[data-set-lang="%s"]' % langs[0])
        pg.wait_for_timeout(250)
    v['back_lang'] = pg.evaluate('document.documentElement.lang')
    return v


def run_vp(browser, name, w, h):
    errs = []
    ctx = browser.new_context(viewport={'width': w, 'height': h})
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(400)
    first_skill = pg.evaluate('(()=>{const e=document.querySelector("#grid .card .nm");return e?e.textContent:""})()')
    out = {'errors': list(errs), 'overflowX': overflow_x(pg), 'cards': count(pg, '#grid .card'), 'dom': pg.evaluate('document.getElementsByTagName("*").length'),
           'lang_texts': pg.evaluate('SK.map(function(s){return s.d}).concat(TASKS.map(function(t){return t.l}),CHEAT.map(function(r){return r[1]+" "+r[3]}))')}
    fr = raf_scroll(pg)
    out.update({'frame_median': fr['median'], 'frame_p95': fr['p95'], 'frame_max': fr['max'], 'nframes': fr['n']})
    out['overflow_after_scroll'] = overflow_x(pg)
    i = interactions(pg, first_skill)
    pg.reload()
    pg.wait_for_timeout(400)
    out['v2'] = v2_checks(pg, name)
    i['errors_after'] = list(errs)
    out['interactions'] = i
    # screenshot: viewport nyata dulu (kartu content-visibility:auto kosong di full-page), lalu full-page dengan override
    pg.reload()
    pg.wait_for_timeout(500)
    pg.evaluate('window.scrollTo({top:document.getElementById("grid").getBoundingClientRect().top+scrollY-150,behavior:"instant"})')
    pg.wait_for_timeout(500)
    pg.screenshot(path=str(OUT / ('shot-viewport-explorer-%s.png' % name)))
    if name == 'mobile':
        pg.evaluate('scrollTo(0,0)')
        pg.wait_for_timeout(200)
        pg.screenshot(path=str(OUT / 'shot-mobile-dark.png'))
    pg.evaluate('window.scrollTo({top:0,behavior:"instant"})')
    pg.add_style_tag(content='.card{content-visibility:visible!important}')
    pg.screenshot(path=str(OUT / ('shot-%s.png' % name)), full_page=True)
    ctx.close()
    return out


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    res['desktop'] = run_vp(browser, 'desktop', 1053, 760)
    res['mobile'] = run_vp(browser, 'mobile', 390, 844)
    ctx = browser.new_context(viewport={'width': 347, 'height': 700})
    pg = ctx.new_page()
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(300)
    res['phone_iframe_overflowX'] = overflow_x(pg)
    ctx.close()
    browser.close()

cheat_expect = opt('cheat_rows')
if cheat_expect is None:
    cheat_expect = CARDS
for name in ('desktop', 'mobile'):
    d = res[name]
    i = d['interactions']
    t = name + ': '
    need(not d['errors'] and not i['errors_after'], t + 'JS errors %s' % (d['errors'] + i['errors_after']))
    need(d['overflowX'] == 0 and d['overflow_after_scroll'] == 0, t + 'overflowX %s / %s' % (d['overflowX'], d['overflow_after_scroll']))
    need(d['cards'] == CARDS, t + 'cards %s != %s' % (d['cards'], CARDS))
    need(d['frame_median'] <= MAX_MEDIAN, t + 'frame median %s > %s' % (d['frame_median'], MAX_MEDIAN))
    need(i.get('life_detail_ok', False) and i.get('ship_detail_ok', False), t + 'empty diagram detail')
    for key in ('life', 'ship'):
        dg = i.get(key + '_diagram')
        if not dg or not dg.get('nodes'):
            continue
        need(not dg['clipped'], t + '%s diagram clips nodes, text, edges or strokes: %s (viewBox %s)' % (key, dg['clipped'][:4], dg['viewBox']))
        need(max(dg['dead'].values()) <= 24, t + '%s diagram has dead space around its content %s (viewBox %s)' % (key, dg['dead'], dg['viewBox']))
    need(i['search_expect_ok'], t + 'search results do not match (%s)' % i['search_count'])
    need(i['chips_match_counts'] and i['chips_sum_equals_total'], t + 'chip counts do not match the cards')
    need(i['card_open'] and i['out_label'] == STR['illustrative'], t + 'card open / label %r' % STR['illustrative'])
    need(i['open_all'] == CARDS and i['close_all'] == 0, t + 'open/close all %s/%s' % (i['open_all'], i['close_all']))
    need(i['picker_ok'], t + 'picker')
    need(i['scn_ok'], t + 'scenario stepper')
    need(i['copy_btn'] == STR['copied'], t + 'copy button')
    if cheat_expect:
        need(i['cheat_rows'] == cheat_expect, t + 'cheat rows %s != %s' % (i['cheat_rows'], cheat_expect))
    if i['tools'] > 1:
        need(i.get('tool_arrow_moved', False), t + 'arrow keys on the install tabs')
        if opt('tool_contains'):
            need(i.get('tool_contains_ok', False), t + 'tool panel lacks the expected text')
    if opt('tools') is not None:
        need(i['tools'] == int(opt('tools')), t + 'install tabs %s != %s' % (i['tools'], opt('tools')))
    if opt('scenarios') is not None:
        need(i['scn_count'] == int(opt('scenarios')), t + 'scenarios %s != %s' % (i['scn_count'], opt('scenarios')))

need(res['phone_iframe_overflowX'] == 0, '347px iframe width overflowX %s' % res['phone_iframe_overflowX'])
for name in ('desktop', 'mobile'):
    v = res[name]['v2']
    t = name + ': '
    need(v['default_theme'] == 'dark', t + 'default theme is %s, expected dark' % v['default_theme'])
    need(v['default_lang'] == (LANG or v['default_lang']), t + 'default language %s, expected %s' % (v['default_lang'], LANG))
    need(v['light_theme'] == 'light', t + 'theme toggle did not reach light')
    need(v['layout']['single'], t + 'skills are not one column (%s columns, %s left edges)' % (v['layout']['cols'], v['layout']['lefts']))
    fz = v['layout']['font']
    need(15.5 <= fz['body'] <= 16.5 and fz['h1'] <= 34 and 20 <= fz['h2'] <= 24 and 13 <= fz['pre'] <= 14.5 and 13.5 <= fz['d'] <= 14.5, t + 'type is not the comfortable 16/14 scale %s' % fz)
    need(v['open_rows'] == CARDS and v['grew'], t + 'open all: %s rows open, grew %s' % (v['open_rows'], v['grew']))
    need(not v['clip'], t + 'open rows clip content: %s' % v['clip'])
    for th in ('dark', 'light'):
        c = v['contrast_' + th]
        need(c['nbad'] == 0, t + '%s contrast below AA on %d elements: %s' % (th, c['nbad'], c['bad'][:4]))
    for l, lv in v['langs'].items():
        need(lv['html_lang'] == l and lv['cards'] == CARDS and (lv['nav_changed'] or opt('allow_untranslated')) and lv['overflowX'] == 0 and lv['row_opens'],
             t + 'language %s switch failed %s' % (l, lv))
        need(lv['wrong_language'] is None, t + '%s page text looks like the wrong language %s' % (l, lv['wrong_language']))
    need(v['back_lang'] == LANG, t + 'switching back to %s failed' % LANG)
    need(v['switch_buttons'] == len(PAGE_LANGS or [LANG]) or len(PAGE_LANGS or [LANG]) < 2, t + 'language switch has %s buttons for %s languages' % (v['switch_buttons'], len(PAGE_LANGS)))
    if not opt('allow_untranslated'):
        for l, bl in v['english_blobs'].items():
            need(not bl, t + '%s view still has English prose (prompts, explanations): %s' % (l, bl[:3]))
if not opt('allow_untranslated'):
    for l, lc in LOCS.items():
        need(not lc.get('untranslated'), '%s locale has %d untranslated keys (translate src/%s/locale.json)' % (l, len(lc.get('untranslated') or []), l))
if PAGE_LANGS:
    need(re.search(r'<html[^>]*data-theme="dark"', html) is not None, '<html> is missing data-theme="dark"')
need('id="banding"' not in html, 'comparison section #banding is present (pages must not compare with other repos)')

# ---- sourced-flow budgets (single-skill vs multi-skill)
def field_srcs(blob):
    return re.findall(r'(?:\bsrc:|"src"\s*:)\s*"((?:\\.|[^"\\])*)"', blob or '')

mode = (res['desktop']['interactions'] or {}).get('mode') or ('single-skill' if CARDS == 1 else 'multi-skill')
res['mode'] = mode
need('id="alur"' in html, 'flow section #alur is missing')
life_n = res['desktop']['interactions'].get('life_nodes') or 0
scn_n = res['desktop']['interactions'].get('scn_count') or 0
if mode == 'single-skill':
    need(life_n >= 5, 'single-skill flow has %s nodes, need at least 5' % life_n)
    need(6 <= scn_n <= 10, 'single-skill scenarios %s, need 6 to 10' % scn_n)
else:
    need(4 <= life_n <= 6, 'multi-skill flow has %s nodes, need 4 to 6' % life_n)
    need(3 <= scn_n <= 5, 'multi-skill scenarios %s, need 3 to 5' % scn_n)
need(not res['desktop']['interactions'].get('stray_code'), 'script text is visible in the page body (code outside the script tag)')
if mode == 'single-skill':
    of = res['desktop']['interactions'].get('opts_filled') or [-1, -1]
    need(of[0] > 0 and of[1] > 0, 'single-skill options and edge-case blocks are empty (%s)' % of)
closed = res['desktop']['interactions'].get('closed_cards') or []
need(len(closed) == CARDS, 'closed-card count %s != %s' % (len(closed), CARDS))
max_extra = 6 if mode == 'single-skill' else 3
vis_cap = 320
for n, c in enumerate(closed, 1):
    need(c.get('prompts', 0) <= 1, 'card %s shows %s example prompts when closed (max 1)' % (n, c.get('prompts')))
    need(c.get('extras', 0) <= max_extra, 'card %s has %s extra examples, cap is %s' % (n, c.get('extras'), max_extra))
    need(c.get('vis', 0) <= vis_cap, 'card %s closed visible text is %s characters (cap %s)' % (n, c.get('vis'), vis_cap))
srcs = field_srcs(html)
todo_src = [s for s in srcs if 'TODO-TEXT' in s or s.strip() == '']
need(not todo_src, '%d src fields are empty or still TODO-TEXT' % len(todo_src))
census_file = ROOT / 'census.json'
if census_file.exists() and srcs:
    allowed = set()
    try:
        cen = json.loads(census_file.read_text(encoding='utf8'))
        allowed = {x.get('path') for x in (cen.get('source_files') or []) if x.get('path')}
    except Exception:
        allowed = set()
    if allowed:
        def src_file(s):
            m = re.match(r'([\w./-]+\.[A-Za-z][A-Za-z0-9]*)', s.strip())
            return m.group(1) if m else s
        bad = [s for s in srcs if 'TODO-TEXT' not in s and src_file(s) not in allowed and s not in allowed]
        need(not bad, 'src paths not in census source_files: %s' % ', '.join(bad[:6]))
res['flow_budget'] = {'mode': mode, 'life_nodes': life_n, 'scenarios': scn_n, 'src_count': len(srcs)}
copy_hits = lint_html(html)
res['copy_lint'] = {'count': len(copy_hits), 'hits': copy_hits[:30]}
if opt('slop_fail'):
    need(not copy_hits, 'copy lint: ' + '; '.join('%s (%s)' % (h['phrase'], h['where']) for h in copy_hits[:6]))

lang_texts = res['desktop']['lang_texts']
wl = wrong_language(lang_texts)
need(wl is None, 'card summaries and picker text look like the wrong language for %s (foreign vs native stopwords: %s)' % (BASE, wl))
res['pass'] = not fails
res['failures'] = fails
(OUT / 'verify-out.json').write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding='utf8')
print(json.dumps({'pass': res['pass'], 'failures': fails, 'hex': static['hex_found'], 'copy_lint': res['copy_lint']['count'],
                  'cards': {'desktop': res['desktop']['cards'], 'mobile': res['mobile']['cards']},
                  'frame_median': {'desktop': res['desktop']['frame_median'], 'mobile': res['mobile']['frame_median']},
                  'overflowX': {'desktop': res['desktop']['overflowX'], 'mobile': res['mobile']['overflowX'], 'phone_iframe_347': res['phone_iframe_overflowX']},
                  'v2': {k: {'theme': res[k]['v2']['default_theme'], 'lang': res[k]['v2']['default_lang'], 'single_column': res[k]['v2']['layout']['single'],
                             'font': res[k]['v2']['layout']['font'], 'open_rows': res[k]['v2']['open_rows'], 'clip': res[k]['v2']['clip'],
                             'contrast_dark_bad': res[k]['v2']['contrast_dark']['nbad'], 'contrast_light_bad': res[k]['v2']['contrast_light']['nbad'],
                             'checked': res[k]['v2']['contrast_dark']['checked'], 'langs': res[k]['v2']['langs'],
                             'switch_buttons': res[k]['v2']['switch_buttons'], 'english_blobs': {l: len(b) for l, b in res[k]['v2']['english_blobs'].items()}} for k in ('desktop', 'mobile')},
                  'errors': {'desktop': res['desktop']['errors'] + res['desktop']['interactions']['errors_after'],
                             'mobile': res['mobile']['errors'] + res['mobile']['interactions']['errors_after']},
                  'details': str(OUT / 'verify-out.json')}, ensure_ascii=False, indent=2))
sys.exit(0 if res['pass'] else 1)
