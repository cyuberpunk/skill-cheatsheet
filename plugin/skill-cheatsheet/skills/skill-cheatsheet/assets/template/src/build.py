#!/usr/bin/env python3
"""Merge src/ into one offline index.html and fill the {{t:key}} UI-string tokens.

Usage:  python3 build.py [SRC_DIR] [--out PATH]
SRC_DIR defaults to the folder of this script. Default output is ../index.html from SRC_DIR.

Multilingual layout (written by draft_data.py; en,id by default, any list with --langs):
  src/build.py, src/langs.json, src/<lang>/{parts, locale.json} per language
  The first language in src/langs.json (else en, then id, then the rest) is the default.
  Output: one shared <head> (CSS), one <template id="L-xx"> per language holding that language's body,
  one <script> per language defining APP.xx (its data + app.js), then boot.js, which mounts the default
  language in dark theme, builds one switch button per language, and switches language and theme in place.
Single-language layout (src/{parts, locale.json}) still builds, as a one-language page with the same switcher hidden.
Part order (fixed): head.css.html, extra.css.html, body.html, data1.js, data2.js, data3.js, app.js, then boot.js once.
In .js parts a token becomes a JS-string-safe value (works inside '...' and "..."); in .html parts it is inserted as HTML.
"""
import argparse, json, pathlib, re, sys

HEAD = ['head.css.html', 'extra.css.html']
JS = ['data1.js', 'data2.js', 'data3.js', 'app.js']
CLOSE = '<' + '/script'  # kept split so no tool rewrites it
ONE_EN = {'skills': 'skill', 'ways': 'way', 'commands': 'command', 'agents': 'agent', 'hook files': 'hook file', 'methods': 'method', 'files': 'file'}
ONE = re.compile(r'(?<![\d.,])\b1 (' + '|'.join(sorted(ONE_EN, key=len, reverse=True)) + r')\b')
TOKEN = re.compile(r'\{\{t:([A-Za-z0-9_]+)\}\}')

ap = argparse.ArgumentParser()
ap.add_argument('src', nargs='?', default=str(pathlib.Path(__file__).resolve().parent))
ap.add_argument('--out')
a = ap.parse_args()
d = pathlib.Path(a.src).resolve()


def lang_dirs():
    if (d / 'locale.json').exists():
        return [d]
    order = []
    lj = d / 'langs.json'
    if lj.exists():
        order = json.loads(lj.read_text(encoding='utf8'))
    found = sorted(p.parent.name for p in d.glob('*/locale.json'))
    rest = [x for x in ('en', 'id') if x in found] + [x for x in found if x not in ('en', 'id')]
    names = [x for x in order if x in found] + [x for x in rest if x not in order]
    if not names:
        sys.exit('No locale.json in %s or its language subfolders (run draft_data.py)' % d)
    return [d / n for n in names]


def filler(ld):
    loc = json.loads((ld / 'locale.json').read_text(encoding='utf8'))
    S, P = loc['strings'], loc.get('params', {})
    lang_code = loc.get('lang') or S.get('_lang') or ld.name
    if loc.get('untranslated'):
        print('WARNING: %s: %d locale keys still in English' % (ld.name, len(loc['untranslated'])), file=sys.stderr)

    def fill(name, text):
        js = name.endswith('.js')

        def sub(m):
            k = m.group(1)
            if k not in S:
                sys.exit('Unknown locale key {{t:%s}} in %s/%s' % (k, ld.name, name))
            v = S[k]
            for pk, pv in P.items():
                v = v.replace('{%s}' % pk, str(pv))
            if lang_code.split('-')[0] == 'en':
                v = ONE.sub(lambda m: '1 ' + ONE_EN[m.group(1)], v)
            if js:
                v = json.dumps(v, ensure_ascii=False)[1:-1].replace("'", "\\'").replace('</', '<\\/')
            return v
        return TOKEN.sub(sub, text)
    return loc.get('lang') or S.get('_lang') or ld.name, fill


def part(ld, p):
    f = ld / p
    if not f.exists():
        f = d / p
    if not f.exists():
        sys.exit('Missing part %s in %s' % (p, ld))
    return f.read_text(encoding='utf8')


dirs = lang_dirs()
langs, templates, scripts, meta = [], [], [], {}
head = None
for ld in dirs:
    code, fill = filler(ld)
    langs.append(code)
    h = fill('head.css.html', part(ld, 'head.css.html'))
    t = re.search(r'<title>(.*?)</title>', h, re.S)
    m = re.search(r'<meta name="description" content="([^"]*)"', h)
    meta[code] = {'title': t.group(1).strip() if t else '', 'desc': m.group(1) if m else '', 'name': json.loads((ld / 'locale.json').read_text(encoding='utf8'))['strings'].get('_name', code)}
    if head is None:
        head = h + '\n' + fill('extra.css.html', part(ld, 'extra.css.html'))
    body = fill('body.html', part(ld, 'body.html'))
    templates.append('<template id="L-%s">\n%s\n</template>' % (code, body))
    js = '\n'.join(fill(p, part(ld, p)) for p in JS).replace(CLOSE, '<\\/script')
    scripts.append('<script id="app-%s">\nAPP[%s]=function(){\n%s\n};\n' % (code, json.dumps(code), js) + CLOSE + '>')

head = re.sub(r'<html lang="[^"]*"', '<html lang="%s"' % langs[0], head, count=1)
boot = part(dirs[0], 'boot.js') if (dirs[0] / 'boot.js').exists() or (d / 'boot.js').exists() else ''
if not boot:
    sys.exit('Missing boot.js (copy it from assets/template/src)')
out = (head + '\n<body>\n<div id="app"></div>\n' + '\n'.join(templates) +
       '\n<script>var APP={};var META=%s;' % json.dumps(meta, ensure_ascii=False).replace('</', '<\\/') + CLOSE + '>\n' +
       '\n'.join(scripts) + '\n<script>\n' + boot + '\n' + CLOSE + '>\n</body>\n</html>\n')
dest = pathlib.Path(a.out) if a.out else d.parent / 'index.html'
dest.write_text(out, encoding='utf8')
print(dest, len(out), 'languages:', ','.join(langs))
