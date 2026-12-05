#!/usr/bin/env python3
"""Gerbang verifikasi cheatsheet. Tidak pernah mengubah index.html.

Pemakaian:
  python3 verify.py --root /workspace/<repo>-cheatsheet --cards 21 [--search sonner] [--config verify.config.json]

Argumen (CLI menimpa config JSON; kunci config memakai nama yang sama dengan underscore):
  --root DIR            folder berisi index.html (wajib)
  --cards N             jumlah skill di repo (wajib; sama dengan SK.length)
  --search TERM         kata kunci uji pencarian (default: nama skill pertama)
  --search-expect N     jumlah hasil yang diharapkan (opsional)
  --cheat-rows N        baris tabel cheat yang diharapkan (default = --cards; 0 = lewati)
  --scenarios N         jumlah skenario yang diharapkan (opsional)
  --tools N             jumlah tab pasang yang diharapkan (opsional)
  --tool-contains TXT   teks yang harus ada di panel tool tab ke-2 (opsional)
  --life-node ID        data-id simpul #lifeSvg yang diklik (default: simpul pertama)
  --ship-node ID        data-id simpul #shipSvg yang diklik (default: simpul pertama)
  --max-median MS       batas median frame scroll (default 18.5; target sekitar 16.7)
  --out DIR             tempat screenshot dan verify-out.json (default = --root)
  --allow-placeholders  lolos walau masih ada {{PLACEHOLDER}} (untuk menguji template)
  --chrome PATH         default /usr/bin/google-chrome

Gerbang: 0 JS error di 1280x800 dan 390x844 (juga setelah interaksi), overflowX 0, hex hanya daftar izin,
tanpa scrollIntoView/backdrop-filter, jumlah kartu = --cards, median frame <= --max-median, semua interaksi lulus.
Keluar dengan kode 0 jika PASS, 1 jika FAIL. Prasyarat: pip install --break-system-packages playwright; Chrome sistem.
"""
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hex_check import analyze  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--root', required=False)
ap.add_argument('--config')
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
    sys.exit('--root dan --cards wajib (atau di config JSON). Lihat --help.')
ROOT = Path(ROOT)
OUT = Path(opt('out') or ROOT)
OUT.mkdir(parents=True, exist_ok=True)
CHROME = opt('chrome', '/usr/bin/google-chrome')
MAX_MEDIAN = float(opt('max_median', 18.5))
html = (ROOT / 'index.html').read_text(encoding='utf8')
URL = (ROOT / 'index.html').resolve().as_uri()

static = analyze(html)
fails = []


def need(cond, msg):
    if not cond:
        fails.append(msg)


need(not static['hex_not_allowed'], 'warna di luar daftar izin: %s' % static['hex_not_allowed'])
need(static['scrollIntoView'] == 0, 'scrollIntoView muncul %d kali' % static['scrollIntoView'])
need(static['backdrop_filter'] == 0, 'backdrop-filter muncul %d kali' % static['backdrop_filter'])
need(static['content_visibility_on_section'] == 0, 'content-visibility pada section')
if not opt('allow_placeholders'):
    need(static['placeholders_left'] == 0, '%d {{PLACEHOLDER}} tersisa' % static['placeholders_left'])
res = {'static': static}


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
        if txt != 'langkah %d dari %d' % (n, n):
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


def run_vp(browser, name, w, h):
    errs = []
    ctx = browser.new_context(viewport={'width': w, 'height': h})
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(400)
    first_skill = pg.evaluate('(()=>{const e=document.querySelector("#grid .card .nm");return e?e.textContent:""})()')
    out = {'errors': list(errs), 'overflowX': overflow_x(pg), 'cards': count(pg, '#grid .card'), 'dom': pg.evaluate('document.getElementsByTagName("*").length')}
    fr = raf_scroll(pg)
    out.update({'frame_median': fr['median'], 'frame_p95': fr['p95'], 'frame_max': fr['max'], 'nframes': fr['n']})
    out['overflow_after_scroll'] = overflow_x(pg)
    i = interactions(pg, first_skill)
    i['errors_after'] = list(errs)
    out['interactions'] = i
    # screenshot: viewport nyata dulu (kartu content-visibility:auto kosong di full-page), lalu full-page dengan override
    pg.reload()
    pg.wait_for_timeout(500)
    pg.evaluate('window.scrollTo({top:document.getElementById("grid").getBoundingClientRect().top+scrollY-150,behavior:"instant"})')
    pg.wait_for_timeout(500)
    pg.screenshot(path=str(OUT / ('shot-viewport-explorer-%s.png' % name)))
    pg.evaluate('window.scrollTo({top:document.getElementById("alur").getBoundingClientRect().top+scrollY-72,behavior:"instant"})')
    pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / ('shot-viewport-alur-%s.png' % name)))
    pg.evaluate('window.scrollTo({top:0,behavior:"instant"})')
    pg.add_style_tag(content='.card{content-visibility:visible!important}')
    pg.screenshot(path=str(OUT / ('shot-%s.png' % name)), full_page=True)
    ctx.close()
    return out


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    res['desktop'] = run_vp(browser, 'desktop', 1280, 800)
    res['mobile'] = run_vp(browser, 'mobile', 390, 844)
    browser.close()

cheat_expect = opt('cheat_rows')
if cheat_expect is None:
    cheat_expect = CARDS
for name in ('desktop', 'mobile'):
    d = res[name]
    i = d['interactions']
    t = name + ': '
    need(not d['errors'] and not i['errors_after'], t + 'JS error %s' % (d['errors'] + i['errors_after']))
    need(d['overflowX'] == 0 and d['overflow_after_scroll'] == 0, t + 'overflowX %s / %s' % (d['overflowX'], d['overflow_after_scroll']))
    need(d['cards'] == CARDS, t + 'kartu %s != %s' % (d['cards'], CARDS))
    need(d['frame_median'] <= MAX_MEDIAN, t + 'median frame %s > %s' % (d['frame_median'], MAX_MEDIAN))
    need(i.get('life_detail_ok', False) and i.get('ship_detail_ok', False), t + 'detail diagram kosong')
    need(i['search_expect_ok'], t + 'hasil pencarian tidak sesuai (%s)' % i['search_count'])
    need(i['chips_match_counts'] and i['chips_sum_equals_total'], t + 'jumlah chip tidak cocok dengan kartu')
    need(i['card_open'] and i['out_label'] == 'contoh ilustrasi', t + 'kartu terbuka / label contoh ilustrasi')
    need(i['open_all'] == CARDS and i['close_all'] == 0, t + 'buka/tutup semua %s/%s' % (i['open_all'], i['close_all']))
    need(i['picker_ok'], t + 'pemilih')
    need(i['scn_ok'], t + 'stepper skenario')
    need(i['copy_btn'] == 'Tersalin', t + 'tombol salin')
    if cheat_expect:
        need(i['cheat_rows'] == cheat_expect, t + 'baris cheat %s != %s' % (i['cheat_rows'], cheat_expect))
    if i['tools'] > 1:
        need(i.get('tool_arrow_moved', False), t + 'panah keyboard tab pasang')
        if opt('tool_contains'):
            need(i.get('tool_contains_ok', False), t + 'panel tool tidak memuat teks yang diharapkan')
    if opt('tools') is not None:
        need(i['tools'] == int(opt('tools')), t + 'tab pasang %s != %s' % (i['tools'], opt('tools')))
    if opt('scenarios') is not None:
        need(i['scn_count'] == int(opt('scenarios')), t + 'skenario %s != %s' % (i['scn_count'], opt('scenarios')))

res['pass'] = not fails
res['failures'] = fails
(OUT / 'verify-out.json').write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding='utf8')
print(json.dumps({'pass': res['pass'], 'failures': fails, 'hex': static['hex_found'],
                  'cards': {'desktop': res['desktop']['cards'], 'mobile': res['mobile']['cards']},
                  'frame_median': {'desktop': res['desktop']['frame_median'], 'mobile': res['mobile']['frame_median']},
                  'overflowX': {'desktop': res['desktop']['overflowX'], 'mobile': res['mobile']['overflowX']},
                  'errors': {'desktop': res['desktop']['errors'] + res['desktop']['interactions']['errors_after'],
                             'mobile': res['mobile']['errors'] + res['mobile']['interactions']['errors_after']},
                  'details': str(OUT / 'verify-out.json')}, ensure_ascii=False, indent=2))
sys.exit(0 if res['pass'] else 1)
