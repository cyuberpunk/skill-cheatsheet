#!/usr/bin/env python3
"""Draf otomatis dari census: mengisi bagian mekanis template, sisanya ditandai {{TODO-ID: ...}}.

Pemakaian:
  python3 repo_census.py REPO --out census.json
  python3 draft_data.py --census census.json --repo REPO --out OUTDIR [--slug owner/repo]

Hasil:
  OUTDIR/src/        salinan template: data1.js data2.js data3.js body.html head.css.html terisi sebagian
  OUTDIR/census.json baseline untuk census_diff.py (mode pembaruan)
Footer halaman memuat commit (atribut data-commit) supaya pembaruan tahu versi sumbernya.

Yang diisi otomatis: nama skill, deskripsi asli (dikutip), disable-model-invocation, path, jumlah, perintah pasang
dari README, versi, commit, tanggal WIB, lisensi, usulan lima kategori, daftar skill saling rujuk, kolom cara panggil.
Yang butuh penilaian atau prosa Indonesia: {{TODO-ID: ...}} (tidak berisi tanda kurung kurawal tutup, jadi
verify.py tetap GAGAL sampai semuanya diganti). Gunakan --allow-placeholders hanya untuk menguji render draf.
"""
import argparse, json, re, shutil, subprocess, sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / 'assets' / 'template' / 'src'
BULAN = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
GENERIC_DIRS = {'skills', '.claude', '.agents', '.cursor', '.codex', 'plugins', 'plugin', '.github', 'src', ''}
PASTEL = ['#FFE8A3', '#BCDCF7', '#C3EBD2', '#F8CBDC', '#DCD1F6']
IDS = ['d', 'b', 'v', 'r', 's']


def todo(label):
    return '{{TODO-ID: %s}}' % label.replace('}', ')').replace('{', '(')


def clean(s):
    s = (s or '').replace('\u2014', ' - ').replace('\u2013', '-').replace('\u2192', '->')
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'#(\d+)', r'isu \1', s)
    s = s.replace('scrollIntoView', 'scroll into view').replace('backdrop-filter', 'backdrop filter')
    return s


def cap(s, n):
    return s if len(s) <= n else s[:n - 3].rstrip() + '...'


def js(v):
    return json.dumps(v, ensure_ascii=False).replace('</', '<\\/')


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def sh(repo, *a):
    try:
        r = subprocess.run(['git', '-C', str(repo)] + list(a), capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else ''
    except Exception:
        return ''


def rd(p):
    try:
        return Path(p).read_text(encoding='utf8', errors='replace')
    except Exception:
        return ''


# ---------- fakta ----------
def wib(iso):
    try:
        d = datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(timezone(timedelta(hours=7)))
        return '%d %s %d %02d.%02d WIB' % (d.day, BULAN[d.month - 1], d.year, d.hour, d.minute)
    except Exception:
        return 'tanggal tidak tersedia'


def find_license(repo, census):
    for n in ('LICENSE', 'LICENSE.md', 'LICENSE.txt', 'COPYING', 'LICENCE'):
        t = rd(Path(repo) / n)
        if t:
            kinds = [('MIT', r'\bMIT License\b|Permission is hereby granted, free of charge'), ('Apache-2.0', r'Apache License'),
                     ('GPL', r'GNU GENERAL PUBLIC'), ('BSD', r'\bBSD\b|Redistribution and use'), ('ISC', r'\bISC License\b'),
                     ('MPL-2.0', r'Mozilla Public License'), ('Unlicense', r'unlicense')]
            name = next((k for k, rx in kinds if re.search(rx, t, re.I)), None)
            cp = re.search(r'^\s*Copyright.*$', t, re.M | re.I)
            if name:
                return name + (', ' + clean(cp.group(0)) if cp else '')
            return 'lisensi di berkas ' + n
    for m in (census.get('manifests') or {}).values():
        if isinstance(m, dict) and m.get('license'):
            return str(m['license']) + ' (dari manifest)'
    return 'lisensi tidak ditemukan'


def slug_of(census, given):
    if given:
        return given
    rem = (census.get('git') or {}).get('remote') or ''
    m = re.search(r'github\.com[:/]([^/]+/[^/]+?)(?:\.git)?/?$', rem)
    return m.group(1) if m else census.get('name') or 'repo'


CMD_RX = re.compile(r'^(npx|npm|pnpm|yarn|bunx|pip3?|pipx|uvx|brew|git clone|cp|curl|/plugin|claude plugin|claude mcp|gemini|codex|openskills)\b')


def readme_commands(readme, census):
    """[(perintah, judul bagian, nomor baris)] dari blok kode README; cadangan: install_hints census."""
    out, head, infence = [], '', False
    for i, ln in enumerate(readme.split('\n'), 1):
        if ln.strip().startswith('```'):
            infence = not infence
            continue
        m = re.match(r'^#{1,6}\s+(.*)$', ln)
        if m and not infence:
            head = re.sub(r'[`*_]', '', m.group(1)).strip()
            continue
        if infence:
            c = re.sub(r'^\s*(\$|>)\s*', '', ln).strip()
            c = re.sub(r'\s+#\s.*$', '', c)
            if CMD_RX.match(c):
                out.append((c, head, i))
    if not out:
        for h in (census.get('readme') or {}).get('install_hints', []):
            c = h.get('text', '').strip()
            if CMD_RX.match(c):
                out.append((c, '', h.get('line', 0)))
    seen, res = set(), []
    for c, h, i in out:
        if c not in seen:
            seen.add(c)
            res.append((c, h, i))
    return res


def classify(c):
    if c.startswith('/plugin') or c.startswith('claude plugin'):
        return 'Claude Code (plugin)'
    if c.startswith('npx') or c.startswith('openskills'):
        return 'npx skills' if 'skills' in c else 'npx'
    if re.match(r'^(npm|pnpm|yarn|bunx|pip3?|pipx|uvx|brew)\b', c):
        return 'Paket'
    if re.match(r'^(git clone|cp|curl)\b', c):
        return 'Salin manual'
    return 'Lainnya'


def label_for(c, n):
    if c.startswith('/plugin marketplace add') or c.startswith('claude plugin marketplace add'):
        return 'Daftarkan marketplace'
    if '/plugin install' in c or 'plugin install' in c:
        return 'Pasang plugin'
    if c.startswith('npx'):
        return 'Pasang lewat npx'
    return 'Perintah %d' % n


# ---------- kategori ----------
def pretty(d):
    return re.sub(r'[-_]+', ' ', d).strip().capitalize()


def folder_groups(skills):
    g = {}
    for i, s in enumerate(skills):
        parts = Path(s['path']).parts
        par = parts[-3] if len(parts) >= 3 else ''
        if par and par not in GENERIC_DIRS:
            g.setdefault(par, []).append(i)
    return g


def readme_groups(readme, skills):
    names = [s['name'] or s['dir'] for s in skills]
    cur, groups, done = None, {}, set()
    for ln in readme.split('\n'):
        m = re.match(r'^#{2,4}\s+(.*?)\s*#*$', ln)
        if m:
            cur = re.sub(r'[`*_\[\]]', '', re.sub(r'\(.*?\)', '', m.group(1))).strip()
            cur = re.sub(r'[^\w &/+,.-]', '', cur).strip() or None
            continue
        if not cur:
            continue
        for i, n in enumerate(names):
            if i in done:
                continue
            if re.search(r'(?<![\w-])(?:`|\*\*|\[|\|\s*|skills/)' + re.escape(n) + r'(?![\w-])', ln):
                groups.setdefault(cur, []).append(i)
                done.add(i)
    return {k: v for k, v in groups.items() if len(v) >= 2}


def propose(skills, readme):
    """Mengembalikan (cats, sumber, flag). cats = 5 dict {id,name,idx,flagged}."""
    n = len(skills)
    src, groups = None, {}
    fg = folder_groups(skills)
    if len(fg) >= 2 and sum(len(v) for v in fg.values()) >= 0.7 * n:
        groups = {pretty(k): v for k, v in fg.items()}
        src = 'folder induk skill di repo'
    else:
        rg = readme_groups(readme, skills)
        if len(rg) >= 2 and sum(len(v) for v in rg.values()) >= 0.6 * n:
            groups, src = rg, 'judul bagian di README'
    if not groups:
        k = min(5, max(1, n))
        q, r = divmod(n, k)
        groups, pos = {}, 0
        for j in range(k):
            sz = q + (1 if j < r else 0)
            groups[todo('nama grup %d' % (j + 1))] = list(range(pos, pos + sz))
            pos += sz
        return finish(groups, skills, 'tidak ada pengelompokan di repo; dipotong rata menurut urutan folder',
                      'repo tidak punya grup sendiri; nama dan batas grup perlu dinilai')
    assigned = {i for v in groups.values() for i in v}
    rest = [i for i in range(n) if i not in assigned]
    if rest:
        groups['Lainnya'] = rest
    flag = None
    if len(groups) > 5:
        keep = sorted(groups, key=lambda k: -len(groups[k]))[:4]
        merged = [k for k in groups if k not in keep]
        groups2 = {k: groups[k] for k in groups if k in keep}
        groups2['Lainnya'] = [i for k in merged for i in groups[k]]
        flag = 'grup repo digabung: %s menjadi Lainnya' % ', '.join(merged)
        groups = groups2
    elif len(groups) < 5:
        flag = 'repo punya %d grup; slot warna sisanya kosong' % len(groups)
    return finish(groups, skills, src, flag)


def finish(groups, skills, src, flag):
    items = list(groups.items())
    cats = []
    for j in range(5):
        if j < len(items):
            cats.append({'id': IDS[j], 'name': items[j][0], 'idx': items[j][1]})
        else:
            cats.append({'id': IDS[j], 'name': todo('nama grup kosong %d' % (j + 1)), 'idx': []})
    return cats, src, flag


# ---------- skill ----------
TRIG = re.compile(r'((?:Use (?:this |it )?(?:when|for|before|after|to)|Triggers? (?:when|on)|Invoke (?:when|to)|Activate when|Apply when)[^.]*\.?)', re.I)


def crossrefs(raw, me, names):
    out = []
    for n in names:
        if n == me or len(n) < 4:
            continue
        if re.search(r'(?<![\w-])(?:`|\*\*|/|[\w-]+:)' + re.escape(n) + r'(?![\w-])', raw):
            out.append(n)
        if len(out) >= 4:
            break
    return out


def build_sk(census, repo, cats, prefix):
    skills = census['skills']
    names = [s['name'] or s['dir'] for s in skills]
    catof = {}
    for c in cats:
        for i in c['idx']:
            catof[i] = c
    sub = {}
    folder = folder_groups(skills)
    for k, v in folder.items():
        for i in v:
            sub[i] = k
    rows = []
    for i, s in enumerate(skills):
        n = names[i]
        user = bool(s.get('disable_model_invocation'))
        desc = clean(s.get('description'))
        m = TRIG.search(desc)
        t = 'Kutipan SKILL.md: "%s"' % cap(m.group(1).rstrip('.'), 200) if m else todo('kapan dipakai: %s' % n)
        other = [k for k in (s.get('other_frontmatter') or {})]
        x = 'Deskripsi asli: "%s" Berkas: %s.' % (cap(desc, 420), s['path'])
        if other:
            x += ' Frontmatter lain: %s.' % ', '.join(sorted(other))
        raw = rd(Path(repo) / s['path'])
        cmd = ('Hanya kamu yang mengetik (frontmatter disable-model-invocation: true).' if user
               else 'Bisa terpicu otomatis (tidak ada disable-model-invocation).')
        rows.append({
            'n': n, 'c': catof[i]['id'], 'g': pretty(sub[i]) if i in sub else '', 'inv': 'user' if user else 'model',
            'cmd': cmd, 'd': todo('ringkas 1 kalimat: %s' % n), 't': t, 'i': todo('contoh input: %s' % n),
            'o': [todo('contoh output: %s' % n)], 's': crossrefs(raw, n, names), 'x': x})
    return rows


def sk_js(rows):
    out = []
    for r in rows:
        out.append('{n:%s,c:%s,g:%s,inv:%s,\n cmd:%s,\n d:%s,\n t:%s,\n i:%s,\n o:%s,\n s:%s,\n x:%s}' % (
            js(r['n']), js(r['c']), js(r['g']), js(r['inv']), js(r['cmd']), js(r['d']), js(r['t']), js(r['i']),
            js(r['o']), js(r['s']), js(r['x'])))
    return '[\n' + ',\n'.join(out) + '\n]'


def call_prefix(readme, census):
    for m in (census.get('manifests') or {}).values():
        nm = m.get('name') if isinstance(m, dict) else None
        if nm:
            if re.search(r'/' + re.escape(nm) + r':[a-z]', readme):
                return '/' + nm + ':'
            if re.search(r'(?<![\w/-])' + re.escape(nm) + r':[a-z]', readme):
                return nm + ':'
    return ''


# ---------- data2 ----------
def build_tools(cmds, census, n_user, n_skills, prefix, readme_name):
    groups = {}
    for c, h, i in cmds:
        groups.setdefault(classify(c), []).append((c, h, i))
    tools = []
    upd_rx = re.compile(r'update|upgrade|pull', re.I)
    for name, items in groups.items():
        inst = [[label_for(c, k + 1), c] for k, (c, h, i) in enumerate(items)]
        upds = [c for c, h, i in items if upd_rx.search(c)]
        upd = 'README menyebut: %s' % upds[0] if upds else 'README tidak menyebut perintah pembaruan.'
        heads = sorted({h for c, h, i in items if h})
        lines = ', '.join(str(i) for c, h, i in items[:3])
        src = '%s baris %s%s' % (readme_name, lines, ' · ' + heads[0] if heads else '')
        inv = ('Setelah terpasang, panggil dengan nama skill%s. %d dari %d skill hanya jalan jika kamu yang mengetik.'
               % (' (awalan %s)' % prefix if prefix else '', n_user, n_skills))
        note = 'Perintah dikutip apa adanya dari README.'
        if name == 'Claude Code (plugin)':
            ms = [v.get('name') for v in (census.get('manifests') or {}).values() if isinstance(v, dict) and v.get('name')]
            if ms:
                note = 'Manifest .claude-plugin memakai nama: %s. Perintah dikutip dari README.' % ', '.join(ms)
        tools.append({'name': name, 'lvl': '%d perintah di README' % len(items), 'inst': inst, 'inv': inv, 'upd': upd,
                      'note': note, 'src': src, 'mx': [items[0][0], 'tidak disebut README' if not upds else upds[0], '%d skill' % n_skills]})
    if not tools:
        tools.append({'name': todo('cara pasang dari README'), 'lvl': 'README tidak menyebut perintah pasang',
                      'inst': [['Perintah', todo('perintah pasang, atau tulis README tidak menyebut')]],
                      'inv': 'Panggil dengan nama skill.', 'upd': 'README tidak menyebut perintah pembaruan.',
                      'note': 'Tidak ada perintah pasang yang terdeteksi di README.', 'src': readme_name,
                      'mx': ['tidak disebut README', 'tidak disebut README', '%d skill' % n_skills]})
    return tools


def tools_js(tools):
    out = []
    for t in tools:
        out.append('{name:%s,lvl:%s,\n inst:%s,\n inv:%s,\n upd:%s,\n note:%s,\n src:%s,\n mx:%s}' % (
            js(t['name']), js(t['lvl']), js(t['inst']), js(t['inv']), js(t['upd']), js(t['note']), js(t['src']), js(t['mx'])))
    return '[\n' + ',\n'.join(out) + '\n]'


def names_list(rows, k=10):
    ns = [r['n'] for r in rows]
    return ', '.join(ns[:k]) + (' dan %d lainnya' % (len(ns) - k) if len(ns) > k else '')


def build_life(cats, rows):
    nodes, k = [], 0
    for c in cats:
        mem = [r for r in rows if r['c'] == c['id']]
        if not mem:
            continue
        nodes.append({'id': 'g_' + c['id'], 'x': 16 + k * 176, 'y': 68, 'w': 156, 'h': 70, 'fill': PASTEL[IDS.index(c['id'])],
                      't': cap(re.sub(r'\{\{TODO-ID: ?|\}\}', '', c['name']), 18), 's': '%d skill' % len(mem),
                      'd': 'Skill di grup ini: %s.' % names_list(mem), 'to': []})
        k += 1
    return nodes


def build_ship(rows, prefix):
    user = [r for r in rows if r['inv'] == 'user']
    model = [r for r in rows if r['inv'] != 'user']
    nodes = [{'id': 'kamu', 'x': 16, 'y': 80, 'w': 170, 'h': 70, 'fill': '#FFE8A3', 't': 'Kamu mengetik', 's': prefix + 'nama-skill' if prefix else 'nama skill',
              'd': 'Ejaan panggil: %s. Awalan dari README: %s.' % ((prefix + 'nama-skill') if prefix else 'nama skill', prefix or 'README tidak menyebut awalan'),
              'to': []}]
    if user:
        nodes[0]['to'] = ['hanya']
        nodes.append({'id': 'hanya', 'x': 260, 'y': 16, 'w': 200, 'h': 70, 'fill': '#BCDCF7', 't': 'Hanya pengguna',
                      's': '%d skill' % len(user), 'd': 'disable-model-invocation: true pada %s.' % names_list(user), 'to': []})
    if model:
        nodes[0]['to'] = nodes[0]['to'] + ['otomatis']
        nodes.append({'id': 'otomatis', 'x': 260, 'y': 144 if user else 80, 'w': 200, 'h': 70, 'fill': '#DCD1F6',
                      't': 'Kamu atau agen', 's': '%d skill' % len(model),
                      'd': 'Tidak ada disable-model-invocation pada %s.' % names_list(model), 'to': []})
    return nodes


def node_js(n):
    keys = ['id', 'x', 'y', 'w', 'h', 'fill', 't', 's', 'd', 'to']
    return '  {' + ','.join('%s:%s' % (k, js(n[k])) for k in keys) + '}'


# ---------- tulis ----------
def sub1(text, old, new, label):
    if old not in text:
        raise SystemExit('template berubah: tidak menemukan %s' % label)
    return text.replace(old, new, 1)


def rx1(text, pattern, repl, label, flags=re.S):
    new, k = re.subn(pattern, lambda m: repl, text, count=1, flags=flags)
    if not k:
        raise SystemExit('template berubah: tidak menemukan %s' % label)
    return new


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--census', required=True)
    ap.add_argument('--repo', help='folder repo (default: root di census)')
    ap.add_argument('--out', required=True)
    ap.add_argument('--slug', help='owner/repo untuk teks halaman')
    a = ap.parse_args()
    census = json.loads(Path(a.census).read_text(encoding='utf8'))
    repo = Path(a.repo or census['root'])
    if not repo.is_dir():
        raise SystemExit('folder repo tidak ada: %s (beri --repo)' % repo)
    skills = census['skills']
    if not skills:
        raise SystemExit('census tidak memuat skill')
    out = Path(a.out)
    src = out / 'src'
    if src.exists():
        raise SystemExit('%s sudah ada; hapus dulu atau pilih folder lain (agar edit manual tidak tertimpa)' % src)
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(TEMPLATE, src)
    (out / 'census.json').write_text(json.dumps(census, ensure_ascii=False, indent=1), encoding='utf8')

    rname = (census.get('readme') or {}).get('files') or ['README.md']
    readme = rd(repo / rname[0]) if (census.get('readme') or {}).get('files') else ''
    slug = slug_of(census, a.slug)
    git = census.get('git') or {}
    commit = (git.get('head') or '')[:7]
    tag = sh(repo, 'describe', '--tags', '--abbrev=0')
    ver = tag or 'tidak ada tag rilis'
    date = wib(git['date']) if git.get('date') else 'tanggal tidak tersedia'
    lic = find_license(repo, census)
    prefix = call_prefix(readme, census)
    n = len(skills)
    nc, na, nh = len(census.get('commands') or []), len(census.get('agents') or []), len(census.get('hooks') or [])

    cats, msrc, flag = propose(skills, readme)
    rows = build_sk(census, repo, cats, prefix)
    n_user = sum(1 for r in rows if r['inv'] == 'user')
    cmds = readme_commands(readme, census)
    tools = build_tools(cmds, census, n_user, n, prefix, rname[0])
    life, ship = build_life(cats, rows), build_ship(rows, prefix)

    # --- data1.js
    d1 = (src / 'data1.js').read_text(encoding='utf8')
    cats_js = 'var CATS=[\n' + ',\n'.join('  {id:%s,name:%s,mk:%s}' % (js(c['id']), js(c['name']), js(str(j + 1))) for j, c in enumerate(cats)) + '\n];'
    d1 = rx1(d1, r'var CATS=\[.*?\n\];', cats_js, 'CATS')
    d1 = rx1(d1, r'var INV=\{.*?\n\};', 'var INV={\n  user:{t:"hanya kamu yang mengetik",c:"invu"},\n  model:{t:"bisa otomatis",c:"invm"}\n};', 'INV')
    d1 = rx1(d1, r'var CALL_PREFIX="[^"]*";', 'var CALL_PREFIX=%s;' % js(prefix), 'CALL_PREFIX')
    d1 = rx1(d1, r'var PICKER_NOTE="[^"]*";', 'var PICKER_NOTE=%s;' % js('Urutan dan alasan adalah **contoh ilustrasi**; periksa SKILL.md tiap skill sebelum dipakai.'), 'PICKER_NOTE')
    d1 = rx1(d1, r'var SK=\[.*\n\];', 'var SK=' + sk_js(rows) + ';', 'SK')
    (src / 'data1.js').write_text(d1, encoding='utf8')

    # --- data2.js
    d2 = (src / 'data2.js').read_text(encoding='utf8')
    d2 = rx1(d2, r'var TOOLS=\[.*?\n\];', 'var TOOLS=' + tools_js(tools) + ';', 'TOOLS')
    d2 = rx1(d2, r'var LIFE_META=\{[^\n]*\};', 'var LIFE_META={first:%s,caption:"",captionY:204};' % js(life[0]['id']), 'LIFE_META')
    d2 = rx1(d2, r'var LIFE=\[.*?\n\];', 'var LIFE=[\n' + ',\n'.join(node_js(x) for x in life) + '\n];', 'LIFE')
    d2 = rx1(d2, r'var SHIP_META=\{[^\n]*\};', 'var SHIP_META={first:"kamu"};', 'SHIP_META')
    d2 = rx1(d2, r'var SHIPG=\[.*?\n\];', 'var SHIPG=[\n' + ',\n'.join(node_js(x) for x in ship) + '\n];', 'SHIPG')
    (src / 'data2.js').write_text(d2, encoding='utf8')

    # --- data3.js
    d3 = (src / 'data3.js').read_text(encoding='utf8')
    s1, s2 = rows[0]['n'], rows[min(1, n - 1)]['n']
    tasks = 'var TASKS=[\n{id:"tugas-1",l:%s,\n p:%s,\n steps:[\n  {n:%s,w:%s}\n ]}\n];' % (
        js(todo('situasi 1, diawali Aku sedang')), js(todo('prompt contoh')), js(s1), js(todo('alasan langkah')))
    d3 = rx1(d3, r'var TASKS=\[.*?\n\];', tasks, 'TASKS')
    stp = [(s1,)] + ([(s2,)] if s2 != s1 else [])
    steps = ',\n'.join('  {n:%s,sk:%s,a:%s,p:%s,d:%s,o:%s}' % (js(x[0]), js(x[0]), js(next(r['g'] or next(c['name'] for c in cats if c['id'] == r['c']) for r in rows if r['n'] == x[0])),
                                                           js(todo('prompt')), js(todo('penjelasan')), js(todo('output ilustrasi'))) for x in stp)
    scn = 'var SCN=[\n{t:%s,\n out:%s,\n steps:[\n%s\n ]}\n];' % (js(todo('judul skenario 1')), js(todo('sketsa output akhir')), steps)
    d3 = rx1(d3, r'var SCN=\[.*?\n\];', scn, 'SCN')
    cheat = 'var CHEAT=[\n' + ',\n'.join('[%s,%s,%s,%s]' % (js(r['c']), js(todo('kebutuhan: %s' % r['n'])), js(prefix + r['n']), js(todo('hasil: %s' % r['n']))) for r in rows) + '\n];'
    d3 = rx1(d3, r'var CHEAT=\[.*?\n\];', cheat, 'CHEAT')
    (src / 'data3.js').write_text(d3, encoding='utf8')

    # --- head.css.html
    hd = (src / 'head.css.html').read_text(encoding='utf8')
    plain = lambda s: re.sub(r'\{\{TODO-ID: ?|\}\}', '', s)
    hd = rx1(hd, r'<title>.*?</title>', '<title>Cheatsheet %s: %d skill, %s</title>' % (slug, n, todo('tagline judul')), 'title')
    hd = rx1(hd, r'<meta name="description" content="[^"]*">', '<meta name="description" content="Cheatsheet interaktif Bahasa Indonesia untuk %s: cara pasang, %d skill, alur, pemilih skill, skenario, dan tabel ringkas.">' % (slug, n), 'meta')
    hd = sub1(hd, '{{GROUPING NOTE}}', ('%s (%s)' % (msrc, flag)) if flag else msrc, 'GROUPING NOTE')
    for c in cats:
        hd = sub1(hd, '{{CAT_%s_NAME}}' % c['id'].upper(), plain(c['name']), 'CAT slot ' + c['id'])
    (src / 'head.css.html').write_text(hd, encoding='utf8')

    # --- body.html
    b = (src / 'body.html').read_text(encoding='utf8')
    b = sub1(b, '{{BRAND_NAME}}', esc(slug.split('/')[-1]), 'BRAND_NAME')
    b = sub1(b, '<a href="#skill">{{N_SKILLS}} skill</a>', '<a href="#skill">%d skill</a>' % n, 'nav skill')
    b = rx1(b, r'<h1>.*?</h1>', '<h1>%s</h1>' % todo('judul hero Indonesia; boleh pakai mark'), 'h1')
    b = rx1(b, r'<p class="lead"><b>\{\{REPO_SLUG\}\}</b>[^\n]*</p>', '<p class="lead"><b>%s</b> %s</p>' % (esc(slug), todo('lead 2 sampai 3 kalimat Indonesia')), 'lead')
    steps_html = []
    picks = [c for c, h, i in cmds][:2]
    labels = ['Pasang dari README', 'Atau cara kedua di README']
    for k, c in enumerate(picks):
        steps_html.append(('<li style="display:grid;gap:8px"><b style="font-weight:500"><span style="font-weight:600">%d.</span> %s</b>\n'
                           '          <div class="cmd"><div class="row"><pre data-copy-src>%s</pre><button class="copy" type="button">Salin</button></div></div>\n        </li>')
                          % (k + 1, labels[k], esc(c)))
    if not picks:
        steps_html.append('<li style="display:grid;gap:8px"><b style="font-weight:500"><span style="font-weight:600">1.</span> README tidak menyebut perintah pasang</b>\n'
                          '          <div class="cmd"><div class="row"><pre data-copy-src>%s</pre><button class="copy" type="button">Salin</button></div></div>\n        </li>' % todo('perintah pasang atau hapus langkah ini'))
    k = len(steps_html) + 1
    steps_html.append('<li style="display:grid;gap:8px"><b style="font-weight:500"><span style="font-weight:600">%d.</span> %s</b>\n'
                      '          <div class="cmd"><div class="row"><pre data-copy-src>%s</pre><button class="copy" type="button">Salin</button></div></div>\n        </li>'
                      % (k, todo('langkah pertama pakai'), todo('prompt pertama')))
    b = re.sub(r'(<ol class="steps"[^>]*>\n).*?(\n      </ol>)', lambda m: m.group(1) + '        ' + '\n        '.join(steps_html) + m.group(2), b, count=1, flags=re.S)
    sd = sorted({str(Path(s['path']).parent.parent) for s in skills})
    skills_dir = (sd[0] + '/') if len(sd) == 1 else 'skills/ dan lainnya'
    big = 'font-size:32px;font-weight:300;letter-spacing:-.04em;display:block'
    stat = lambda v, lab: '<div><b style="%s">%s</b><span class="subtle">%s</span></div>' % (big, v, lab)
    stats = '\n      '.join([stat(n, 'skill di folder %s' % esc(skills_dir)), stat(nc, 'command'), stat(na, 'agent'), stat(nh, 'file hook')])
    b = re.sub(r'(<div class="stats">\n      ).*?(\n    </div>\n  </div>\n</section>)', lambda m: m.group(1) + stats + m.group(2), b, count=1, flags=re.S)
    b = sub1(b, '{{JUDUL_PASANG}}', ('%d cara di README' % len(tools)) if cmds else 'README tidak menyebut perintah pasang', 'JUDUL_PASANG')
    tnames = ', '.join(t['name'] for t in tools) if cmds else ''
    lp = ('README menyebut <b>%d cara</b> pasang: %s. ' % (len(tools), esc(tnames))) if cmds else ''
    lp += 'Repo ini punya %d command, %d agent, dan %d file hook menurut census. %s' % (nc, na, nh, todo('periksa tool yang disebut README tanpa langkah'))
    b = rx1(b, r'<p class="lead">\{\{PARAGRAF_PASANG[^\n]*</p>', '<p class="lead">%s</p>' % lp, 'PARAGRAF_PASANG')
    b = rx1(b, r'<h2>\{\{JUDUL_ALUR\}\}:[^\n]*</h2>', '<h2>%s</h2>' % todo('judul alur: frasa sorot'), 'h2 alur')
    b = rx1(b, r'<p class="lead">\{\{PARAGRAF_ALUR[^\n]*</p>', '<p class="lead">Satu simpul per grup warna. Panah tidak digambar karena urutan resmi repo perlu dinilai. %s</p>' % todo('paragraf alur: peta resmi repo, klik node'), 'PARAGRAF_ALUR')
    b = sub1(b, 'Diagram alur: {{RINGKAS URUTAN}}', 'Diagram alur: ' + ', '.join(plain(c['name']) for c in cats if c['idx']), 'RINGKAS URUTAN')
    cp = ('Awalan panggil dari README: <code>%s</code>. ' % esc(prefix)) if prefix else 'README tidak menyebut awalan panggil. '
    b = rx1(b, r'<p class="lead" style="font-size:16px">\{\{PARAGRAF_CARA_PANGGIL[^\n]*</p>',
            '<p class="lead" style="font-size:16px">%s%d dari %d skill memakai <code>disable-model-invocation: true</code>, jadi hanya kamu yang boleh memicunya.</p>' % (cp, n_user, n), 'cara panggil')
    layers = [('AWALAN', 'Ejaan panggil', (esc(prefix) + 'nama-skill') if prefix else 'Ketik nama skill; README tidak menyebut awalan.'),
              ('PENGGUNA', 'Hanya kamu', '%d skill: %s.' % (n_user, esc(names_list([r for r in rows if r['inv'] == 'user']))) if n_user else 'Tidak ada skill yang membatasi pemicu.'),
              ('OTOMATIS', 'Kamu atau agen', '%d skill tanpa disable-model-invocation.' % (n - n_user))]
    lay = '\n          '.join('<div class="layer"><span class="k">%s</span><b>%s</b><span>%s</span></div>' % l for l in layers)
    b = re.sub(r'(<div class="layers">\n          ).*?(\n        </div>)', lambda m: m.group(1) + lay + m.group(2), b, count=1, flags=re.S)
    b = sub1(b, '<div class="eyebrow">{{KALIMAT PENGANTAR DIAGRAM}}</div>', '<div class="eyebrow">%s</div>' % todo('kalimat pengantar diagram'), 'eyebrow')
    b = sub1(b, 'Semua <mark>{{N_SKILLS}}</mark> skill', 'Semua <mark>%d</mark> skill' % n, 'h2 skill')
    marks = ', '.join('<mark%s>%s</mark> (%d)' % ('' if j == 0 else ' class="m%d"' % (j + 1), esc(plain(c['name'])), len(c['idx'])) for j, c in enumerate(cats) if c['idx'])
    pet = 'Pemetaan lima warna: %s. Sumber: %s.' % (marks, esc(msrc))
    if flag:
        pet += ' ' + todo('konfirmasi pemetaan: ' + flag)
    for dsc in census.get('discrepancies') or []:
        pet += ' %s: %s.' % ('README tidak menyebut' if dsc.get('kind') == 'skill_not_in_readme' else esc(dsc.get('kind', 'selisih')), esc(', '.join(map(str, dsc.get('items', [])))))
    pet += ' Label <u>contoh ilustrasi</u> menandai contoh, bukan transkrip.'
    b = rx1(b, r'<p class="lead">\{\{PARAGRAF_PEMETAAN_WARNA[^\n]*</p>', '<p class="lead">%s</p>' % pet, 'pemetaan')
    kw = [r['n'] for r in rows[:3]] + [rows[0]['n']] * 3
    b = sub1(b, 'Cari: {{KATA_KUNCI_1}}, {{KATA_KUNCI_2}}, {{KATA_KUNCI_3}}…', 'Cari: %s, %s, %s…' % tuple(kw[:3]), 'kata kunci')
    b = sub1(b, '<h2>{{JUMLAH}} skenario', '<h2>%s skenario' % todo('jumlah'), 'JUMLAH')
    b = rx1(b, r'<p class="lead">\{\{PARAGRAF: kolom lain[^\n]*</p>', '<p class="lead">Kolom ini merujuk README dan SKILL.md repo. %s</p>' % todo('pembanding dari cheatsheet sebelumnya'), 'banding lead')
    vs_rows = [('Fokus', todo('fokus %s' % slug.split('/')[-1]), todo('fokus pembanding')),
               ('Jumlah', '%d skill, %d command, %d agent, %d hook.' % (n, nc, na, nh), todo('jumlah pembanding')),
               ('Cara aktif', '%d skill hanya pengguna, %d otomatis.' % (n_user, n - n_user), todo('cara aktif pembanding')),
               ('Pasang', esc(tools[0]['mx'][0]) if cmds else 'README tidak menyebut', todo('pasang pembanding'))]
    tb = '\n          '.join('<tr><th scope="row">%s</th><td>%s</td><td>%s</td></tr>' % r for r in vs_rows)
    b = re.sub(r'<thead><tr><th scope="col">Hal</th>.*?</thead>\n        <tbody>.*?</tbody>',
               lambda m: '<thead><tr><th scope="col">Hal</th><th scope="col">%s</th><th scope="col">%s</th></tr></thead>\n        <tbody>\n          %s\n        </tbody>' % (esc(slug), todo('nama pembanding'), tb), b, count=1, flags=re.S)
    b = sub1(b, '{{CATATAN EJAAN PANGGIL}}', ('Ejaan panggil memakai awalan <code>%s</code>.' % esc(prefix)) if prefix else 'README tidak menyebut awalan panggil.', 'CATATAN EJAAN')
    files = 'README.md' if (census.get('readme') or {}).get('files') else 'README'
    foot = '<footer data-commit="%s" data-census="census.json">' % esc(git.get('head') or '')
    b = sub1(b, '<footer>', foot, 'footer tag')
    b = rx1(b, r'<span>Sumber: \{\{DAFTAR FILE REPO\}\}[^\n]*</span>',
            '<span>Sumber: README.md dan %d berkas SKILL.md di %s (%s, commit %s, %s, %s). Contoh input dan output adalah ilustrasi; deskripsi yang dikutip mengikuti SKILL.md asli.</span>' % (n, esc(slug), esc(ver), commit or 'tidak ada', date, esc(lic)), 'footer span')
    (src / 'body.html').write_text(b, encoding='utf8')

    for f in src.iterdir():
        if f.suffix in ('.html', '.js') and '{{PLACEHOLDER}}' in f.read_text(encoding='utf8'):
            f.write_text(f.read_text(encoding='utf8').replace('{{PLACEHOLDER}}', 'TODO-ID'), encoding='utf8')

    # --- pemeriksaan: tidak boleh ada placeholder biasa, hanya TODO-ID
    total, per = 0, {}
    for f in sorted(src.iterdir()):
        if f.suffix in ('.html', '.js'):
            t = f.read_text(encoding='utf8')
            allph = re.findall(r'\{\{[^}]+\}\}', t)
            bad = [p for p in allph if not p.startswith('{{TODO-ID:')]
            if bad:
                raise SystemExit('bug draft_data: placeholder tidak tertangani di %s: %s' % (f.name, bad[:3]))
            per[f.name] = len(allph)
            total += len(allph)
    print('draf ditulis ke %s' % src)
    print('census.json disimpan di %s (baseline pembaruan; commit %s)' % (out / 'census.json', commit or '-'))
    print('skill %d (pengguna saja: %d) | command %d | agent %d | hook %d | cara pasang %d' % (n, n_user, nc, na, nh, len(tools)))
    print('kategori: %s' % '; '.join('%s=%d' % (plain(c['name']), len(c['idx'])) for c in cats))
    print('sumber pemetaan: %s%s' % (msrc, ' [TANDAI: %s]' % flag if flag else ''))
    print('TODO-ID tersisa: %d  (%s)' % (total, ', '.join('%s %d' % kv for kv in per.items() if kv[1])))
    print('lanjut: ganti semua TODO-ID (grep -rn "TODO-ID" %s), build.py, verify.py' % src)


if __name__ == '__main__':
    main()
