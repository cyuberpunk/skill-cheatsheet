#!/usr/bin/env python3
"""Merge src/ into one offline index.html and fill the {{t:key}} UI-string tokens from src/locale.json.

Usage:  python3 build.py [SRC_DIR] [--out PATH]
SRC_DIR defaults to the folder of this script (when copied into src/). Default output is ../index.html from SRC_DIR.
Part order (fixed): head.css.html, extra.css.html, body.html, data1.js, data2.js, data3.js, app.js.
locale.json is written by draft_data.py --lang: {"strings": {...}, "params": {...}, "untranslated": [...]}.
In .js parts a token becomes a JS-string-safe value (works inside '...' and "..."); in .html parts it is inserted as HTML.
"""
import argparse, json, pathlib, re, sys

PARTS = ['head.css.html', 'extra.css.html', 'body.html', 'data1.js', 'data2.js', 'data3.js', 'app.js']
TOKEN = re.compile(r'\{\{t:([A-Za-z0-9_]+)\}\}')

ap = argparse.ArgumentParser()
ap.add_argument('src', nargs='?', default=str(pathlib.Path(__file__).resolve().parent))
ap.add_argument('--out')
a = ap.parse_args()
d = pathlib.Path(a.src).resolve()
missing = [p for p in PARTS + ['locale.json'] if not (d / p).exists()]
if missing:
    sys.exit('Missing in %s: %s (locale.json comes from draft_data.py --lang)' % (d, ', '.join(missing)))
loc = json.loads((d / 'locale.json').read_text(encoding='utf8'))
S, P = loc['strings'], loc.get('params', {})
if loc.get('untranslated'):
    print('WARNING: %d locale keys are still in English (translate src/locale.json, then set "untranslated": [])' % len(loc['untranslated']), file=sys.stderr)


def fill(name, text):
    js = name.endswith('.js')

    def sub(m):
        k = m.group(1)
        if k not in S:
            sys.exit('Unknown locale key {{t:%s}} in %s' % (k, name))
        v = S[k]
        for pk, pv in P.items():
            v = v.replace('{%s}' % pk, str(pv))
        if js:
            v = json.dumps(v, ensure_ascii=False)[1:-1].replace("'", "\\'").replace('</', '<\\/')
        return v
    return TOKEN.sub(sub, text)


out = '\n'.join(fill(p, (d / p).read_text(encoding='utf8')) for p in PARTS)
dest = pathlib.Path(a.out) if a.out else d.parent / 'index.html'
dest.write_text(out, encoding='utf8')
print(dest, len(out))
