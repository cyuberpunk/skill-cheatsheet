#!/usr/bin/env python3
"""Gabungkan src/ menjadi satu index.html offline.

Pemakaian:  python3 build.py [SRC_DIR] [--out PATH]
SRC_DIR default = folder skrip ini (saat disalin ke src/). Hasil default = ../index.html dari SRC_DIR.
Urutan bagian (tetap): head.css.html, extra.css.html, body.html, data1.js, data2.js, data3.js, app.js.
"""
import argparse, pathlib, sys

PARTS = ['head.css.html', 'extra.css.html', 'body.html', 'data1.js', 'data2.js', 'data3.js', 'app.js']

ap = argparse.ArgumentParser()
ap.add_argument('src', nargs='?', default=str(pathlib.Path(__file__).resolve().parent))
ap.add_argument('--out')
a = ap.parse_args()
d = pathlib.Path(a.src).resolve()
missing = [p for p in PARTS if not (d / p).exists()]
if missing:
    sys.exit('Bagian tidak ditemukan di %s: %s' % (d, ', '.join(missing)))
out = '\n'.join((d / p).read_text(encoding='utf8') for p in PARTS)
dest = pathlib.Path(a.out) if a.out else d.parent / 'index.html'
dest.write_text(out, encoding='utf8')
print(dest, len(out))
