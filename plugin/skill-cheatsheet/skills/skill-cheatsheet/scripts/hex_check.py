#!/usr/bin/env python3
"""Cek warna dan pola terlarang pada cheatsheet. Tidak pernah mengubah berkas.

Pemakaian:
  python3 hex_check.py FILE [FILE...]        cetak peringatan, exit 0 (tambah --strict: exit 1 bila ada)
  python3 hex_check.py FILE --json           keluaran JSON
  python3 hex_check.py --hook                mode hook PostToolUse Claude Code (baca JSON dari stdin, tidak pernah memblokir)

Daftar izin warna: 5 pastel + 5 netral Asana. Pola terlarang: scrollIntoView, backdrop-filter,
tanda pisah em/en (U+2014, U+2013) di isi halaman, content-visibility pada section, dan sisa {{PLACEHOLDER}}.
"""
import json, re, sys
from pathlib import Path

ALLOWED = {'#ffe8a3', '#bcdcf7', '#c3ebd2', '#f8cbdc', '#dcd1f6',
           '#ffffff', '#f3f3f3', '#0d0d0d', '#0d0e10', '#646f79'}
EMDASH, ENDASH = '\u2014', '\u2013'


def analyze(text):
    hexes = sorted(set(h.lower() for h in re.findall(r'#[0-9a-fA-F]{3,8}\b', text)))
    bad_hex = [h for h in hexes if h not in ALLOWED]
    res = {
        'hex_found': hexes,
        'hex_not_allowed': bad_hex,
        'scrollIntoView': text.count('scrollIntoView'),
        'backdrop_filter': text.count('backdrop-filter'),
        'em_dash': text.count(EMDASH),
        'en_dash': text.count(ENDASH),
        'content_visibility_on_section': len(re.findall(r'(?:^|[,}\s])section[^{}]*\{[^}]*content-visibility', text)),
        'placeholders_left': len(re.findall(r'\{\{[^}]+\}\}', text)),
    }
    warns = []
    if bad_hex:
        warns.append('warna di luar daftar izin: ' + ', '.join(bad_hex) + ' (periksa juga nomor isu ditulis #123, tulis "isu 123")')
    if res['scrollIntoView']:
        warns.append('scrollIntoView muncul %d kali (set nav.scrollLeft / window.scrollTo)' % res['scrollIntoView'])
    if res['backdrop_filter']:
        warns.append('backdrop-filter muncul %d kali (dilarang, termasuk di teks)' % res['backdrop_filter'])
    if res['em_dash'] or res['en_dash']:
        warns.append('tanda pisah em/en: %d / %d (hapus dari isi halaman)' % (res['em_dash'], res['en_dash']))
    if res['content_visibility_on_section']:
        warns.append('content-visibility pada section merusak elemen sticky (hanya .card)')
    res['warnings'] = warns
    return res


def check_file(path):
    return analyze(Path(path).read_text(encoding='utf8', errors='replace'))


def is_cheatsheet_file(p):
    p = Path(p)
    if not p.is_file():
        return False
    if p.name == 'index.html':
        head = p.read_text(encoding='utf8', errors='replace')
        return 'id="grid"' in head and 'id="toolChips"' in head
    if p.suffix in ('.html', '.js') and (p.parent / 'build.py').exists() and (p.parent / 'head.css.html').exists():
        return True
    return False


def hook():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    fp = (data.get('tool_input') or {}).get('file_path')
    if not fp or not is_cheatsheet_file(fp):
        return 0
    res = check_file(fp)
    warns = list(res['warnings'])
    # sisa placeholder hanya relevan untuk index.html hasil build
    if Path(fp).name == 'index.html' and res['placeholders_left']:
        warns.append('masih ada %d {{PLACEHOLDER}} di index.html' % res['placeholders_left'])
    if not warns:
        return 0
    msg = 'skill-cheatsheet: %s\n- ' % fp + '\n- '.join(warns)
    print(json.dumps({'systemMessage': msg,
                      'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext': msg}},
                     ensure_ascii=False))
    return 0


def main(argv):
    if '--hook' in argv:
        return hook()
    strict = '--strict' in argv
    as_json = '--json' in argv
    files = [a for a in argv if not a.startswith('--')]
    if not files:
        print(__doc__)
        return 2
    code, out = 0, {}
    for f in files:
        r = check_file(f)
        out[f] = r
        if not as_json:
            if r['warnings']:
                print('PERINGATAN %s' % f)
                for w in r['warnings']:
                    print('  - ' + w)
            else:
                print('OK %s: hanya warna izin, tanpa pola terlarang' % f)
            if r['placeholders_left']:
                print('  catatan: %d {{PLACEHOLDER}} tersisa' % r['placeholders_left'])
        if r['warnings'] and strict:
            code = 1
    if as_json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    return code


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
