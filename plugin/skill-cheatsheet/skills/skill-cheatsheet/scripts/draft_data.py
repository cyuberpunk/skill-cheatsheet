#!/usr/bin/env python3
"""Auto-draft from the census: fills the mechanical parts of the template, marks the rest {{TODO-TEXT: ...}}.

Usage:
  python3 repo_census.py REPO --out census.json
  python3 draft_data.py --census census.json --repo REPO --out OUTDIR --lang CODE [--slug owner/repo]

--lang CODE is the language of the generated page (en, id, ja, pt-BR, ...). Decide it first: an explicit request
("in Japanese"), else the language the user writes in, else en. en and id ship fully (assets/locales/*.json).
For any other code the page is drafted from the English table and src/locale.json lists "untranslated" keys:
translate every value in src/locale.json (keep keys, HTML tags and {placeholders}), then set "untranslated": [].

Output:
  OUTDIR/src/        template copy: data1.js data2.js data3.js body.html head.css.html partly filled, plus locale.json
  OUTDIR/census.json baseline for census_diff.py (update mode)
The footer carries the commit (data-commit attribute) so updates know their source version.

Filled automatically: skill names, original descriptions (quoted), disable-model-invocation, paths, counts, install commands
from the README, version, commit, date (WIB), license, a proposal of five categories, the cross-reference list, the call column.
Anything needing judgment or prose in the page language: {{TODO-TEXT: ...}} (no closing braces inside, so verify.py
FAILS until every one is replaced). Use --allow-placeholders only to test-render a draft.

When the census mode is single-skill, the draft also fills a 5-step flow (trigger to verify), 6 to 10 sourced
scenarios, and a page section for options and edge cases. For multi-skill it fills a 4 to 6 step overall flow and
3 to 5 cross-skill scenarios; each card shows one-line purpose plus one prompt, with up to 3 extra examples in the
collapsed detail. Every extracted item cites a source file path. Nothing is invented.
"""
import argparse, json, re, shutil, subprocess, sys
from sourced_flow import draft as sourced_draft
from datetime import datetime, timezone, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / 'assets' / 'template' / 'src'
LOCALES = HERE.parent / 'assets' / 'locales'
S = {}
GENERIC_DIRS = {'skills', '.claude', '.agents', '.cursor', '.codex', 'plugins', 'plugin', '.github', 'src', ''}
PASTEL = ['#FFE8A3', '#BCDCF7', '#C3EBD2', '#F8CBDC', '#DCD1F6']
IDS = ['d', 'b', 'v', 'r', 's']


def load_locale(lang, locale_file=None):
    """Fill S with the full string table for lang: --locale-file if given, else the shipped assets/locales/<lang>.json.
    Every key of en.json must be present; a language with no table stops here so it is translated first, not half-English."""
    S.clear()
    en = json.loads((LOCALES / 'en.json').read_text(encoding='utf8'))
    f = Path(locale_file) if locale_file else next((LOCALES / (c + '.json') for c in (lang, lang.split('-')[0]) if (LOCALES / (c + '.json')).exists()), None)
    if f is None:
        # no shipped table: start from English, mark every key untranslated. The agent translates src/<lang>/locale.json
        # (and the English d_* sentences already written into the data) before build; verify.py fails while "untranslated" is not empty.
        print("note: no locale table for '%s'; drafted from English. Translate src/%s/locale.json, then set \"untranslated\": []" % (lang, lang), file=sys.stderr)
        S.update(en)
        S['_lang'] = lang
        S['_name'] = lang
        S['_untranslated'] = sorted(k for k in en if not k.startswith('_'))
        return
    tab = json.loads(f.read_text(encoding='utf8'))
    miss = [k for k in en if k not in tab]
    if miss:
        raise SystemExit('%s lacks %d keys: %s' % (f, len(miss), ', '.join(miss[:8]) + (' ...' if len(miss) > 8 else '')))
    S.update(tab)
    S['_lang'] = lang


ONE_EN = {'skills': 'skill', 'ways': 'way', 'commands': 'command', 'agents': 'agent', 'hook files': 'hook file', 'methods': 'method', 'files': 'file'}


def one(text):
    """English singular after the number 1 ("1 skills" -> "1 skill"). Other languages are left alone."""
    if not S.get('_lang', 'en').startswith('en'):
        return text
    return re.sub(r'(?<![\d.,])\b1 (' + '|'.join(sorted(ONE_EN, key=len, reverse=True)) + r')\b', lambda m: '1 ' + ONE_EN[m.group(1)], text)


def T(key, **kw):
    v = S[key]
    return one(v.format(**kw)) if kw else v


def todo(label):
    return '{{TODO-TEXT: %s}}' % label.replace('}', ')').replace('{', '(')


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


# ---------- facts ----------
def wib(iso):
    try:
        d = datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(timezone(timedelta(hours=7)))
        return '%d %s %d %02d.%02d WIB' % (d.day, T('d_months').split(',')[d.month - 1], d.year, d.hour, d.minute)
    except Exception:
        return T('d_no_date')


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
            return T('d_lic_file', n=n)
    for m in (census.get('manifests') or {}).values():
        if isinstance(m, dict) and m.get('license'):
            return T('d_lic_manifest', l=str(m['license']))
    return T('d_no_license')


def slug_of(census, given):
    if given:
        return given
    rem = (census.get('git') or {}).get('remote') or ''
    m = re.search(r'github\.com[:/]([^/]+/[^/]+?)(?:\.git)?/?$', rem)
    return m.group(1) if m else census.get('name') or 'repo'


CMD_RX = re.compile(r'^(npx|npm|pnpm|yarn|bunx|pip3?|pipx|uvx|brew|git clone|cp|curl|/plugin|claude plugin|claude mcp|gemini|codex|openskills)\b')


def readme_commands(readme, census):
    """[(command, section title, line number)] from README code blocks; fallback: census install_hints."""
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
        return T('d_pkg')
    if re.match(r'^(git clone|cp|curl)\b', c):
        return T('d_manual')
    return T('d_other')


def label_for(c, n):
    if c.startswith('/plugin marketplace add') or c.startswith('claude plugin marketplace add'):
        return T('d_l_market')
    if '/plugin install' in c or 'plugin install' in c:
        return T('d_l_plugin')
    if c.startswith('npx'):
        return T('d_l_npx')
    return T('d_l_cmd', n=n)


# ---------- categories ----------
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
        src = T('d_src_folder')
    else:
        rg = readme_groups(readme, skills)
        if len(rg) >= 2 and sum(len(v) for v in rg.values()) >= 0.6 * n:
            groups, src = rg, T('d_src_readme')
    if not groups:
        k = min(5, max(1, n))
        q, r = divmod(n, k)
        groups, pos = {}, 0
        for j in range(k):
            sz = q + (1 if j < r else 0)
            groups[todo('group name %d' % (j + 1))] = list(range(pos, pos + sz))
            pos += sz
        return finish(groups, skills, T('d_src_none'), T('d_flag_none'))
    assigned = {i for v in groups.values() for i in v}
    rest = [i for i in range(n) if i not in assigned]
    if rest:
        groups[T('d_other')] = rest
    flag = None
    if len(groups) > 5:
        keep = sorted(groups, key=lambda k: -len(groups[k]))[:4]
        merged = [k for k in groups if k not in keep]
        groups2 = {k: groups[k] for k in groups if k in keep}
        groups2[T('d_other')] = [i for k in merged for i in groups[k]]
        flag = T('d_flag_merged', names=', '.join(merged))
        groups = groups2
    elif len(groups) < 5:
        flag = T('d_flag_few', k=len(groups))
    return finish(groups, skills, src, flag)


def finish(groups, skills, src, flag):
    items = list(groups.items())
    cats = []
    for j in range(5):
        if j < len(items):
            cats.append({'id': IDS[j], 'name': items[j][0], 'idx': items[j][1]})
        else:
            cats.append({'id': IDS[j], 'name': todo('name for empty group %d' % (j + 1)), 'idx': []})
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
        t = T('d_quote', q=cap(m.group(1).rstrip('.'), 200)) if m else todo('when to use: %s' % n)
        other = [k for k in (s.get('other_frontmatter') or {})]
        x = T('d_orig', d=cap(desc, 420), p=s['path'])
        if other:
            x += ' ' + T('d_fm', k=', '.join(sorted(other)))
        raw = rd(Path(repo) / s['path'])
        cmd = T('d_cmd_user') if user else T('d_cmd_auto')
        rows.append({
            'n': n, 'c': catof[i]['id'], 'g': pretty(sub[i]) if i in sub else '', 'inv': 'user' if user else 'model',
            'cmd': cmd, 'd': todo('one-sentence summary: %s' % n), 't': t, 'i': todo('example input: %s' % n),
            'o': [todo('example output: %s' % n)], 's': crossrefs(raw, n, names), 'x': x})
    return rows


def sk_js(rows):
    out = []
    for r in rows:
        extra = ''
        if r.get('ex'):
            extra += ',\n ex:%s' % js(r['ex'])
        if r.get('src'):
            extra += ',\n src:%s' % js(r['src'])
        if r.get('opts'):
            extra += ',\n opts:%s' % js(r['opts'])
        if r.get('edges'):
            extra += ',\n edges:%s' % js(r['edges'])
        out.append('{n:%s,c:%s,g:%s,inv:%s,\n cmd:%s,\n d:%s,\n t:%s,\n i:%s,\n o:%s,\n s:%s,\n x:%s%s}' % (
            js(r['n']), js(r['c']), js(r['g']), js(r['inv']), js(r['cmd']), js(r['d']), js(r['t']), js(r['i']),
            js(r['o']), js(r['s']), js(r['x']), extra))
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
        upd = T('d_upd_readme', c=upds[0]) if upds else T('d_upd_none')
        heads = sorted({h for c, h, i in items if h})
        lines = ', '.join(str(i) for c, h, i in items[:3])
        src = '%s line %s%s' % (readme_name, lines, ' · ' + heads[0] if heads else '')
        inv = T('d_inv', pfx=T('d_inv_pfx', p=prefix) if prefix else '', u=n_user, n=n_skills)
        note = T('d_note_cmds')
        if name == 'Claude Code (plugin)':
            ms = [v.get('name') for v in (census.get('manifests') or {}).values() if isinstance(v, dict) and v.get('name')]
            if ms:
                note = T('d_note_manifest', names=', '.join(ms))
        tools.append({'name': name, 'lvl': T('d_lvl', k=len(items)), 'inst': inst, 'inv': inv, 'upd': upd,
                      'note': note, 'src': src, 'mx': [items[0][0], T('d_mx_none') if not upds else upds[0], T('d_n_skills', n=n_skills)]})
    if not tools:
        tools.append({'name': todo('install method from the README'), 'lvl': T('d_lvl_none'),
                      'inst': [[T('d_inst_cmd'), todo('install command, or say the README does not mention one')]],
                      'inv': T('d_inv_plain'), 'upd': T('d_upd_none'),
                      'note': T('d_note_nocmd'), 'src': readme_name,
                      'mx': [T('d_mx_none'), T('d_mx_none'), T('d_n_skills', n=n_skills)]})
    return tools


def tools_js(tools):
    out = []
    for t in tools:
        out.append('{name:%s,lvl:%s,\n inst:%s,\n inv:%s,\n upd:%s,\n note:%s,\n src:%s,\n mx:%s}' % (
            js(t['name']), js(t['lvl']), js(t['inst']), js(t['inv']), js(t['upd']), js(t['note']), js(t['src']), js(t['mx'])))
    return '[\n' + ',\n'.join(out) + '\n]'


def names_list(rows, k=10):
    ns = [r['n'] for r in rows]
    return ', '.join(ns[:k]) + (T('d_and_more', k=len(ns) - k) if len(ns) > k else '')


def build_life(cats, rows):
    nodes, k = [], 0
    for c in cats:
        mem = [r for r in rows if r['c'] == c['id']]
        if not mem:
            continue
        nodes.append({'id': 'g_' + c['id'], 'x': 16 + k * 176, 'y': 68, 'w': 156, 'h': 70, 'fill': PASTEL[IDS.index(c['id'])],
                      't': cap(re.sub(r'\{\{TODO-TEXT: ?|\}\}', '', c['name']), 18), 's': T('d_n_skills', n=len(mem)),
                      'd': T('d_group_skills', names=names_list(mem)), 'to': []})
        k += 1
    return nodes


def build_ship(rows, prefix):
    user = [r for r in rows if r['inv'] == 'user']
    model = [r for r in rows if r['inv'] != 'user']
    sname = T('d_skill_name')
    nodes = [{'id': 'kamu', 'x': 16, 'y': 80, 'w': 170, 'h': 70, 'fill': '#FFE8A3', 't': T('d_you_type'), 's': prefix + sname if prefix else sname,
              'd': T('d_spell', s=(prefix + sname) if prefix else sname, p=prefix or T('d_no_prefix')),
              'to': []}]
    if user:
        nodes[0]['to'] = ['hanya']
        nodes.append({'id': 'hanya', 'x': 260, 'y': 16, 'w': 200, 'h': 70, 'fill': '#BCDCF7', 't': T('d_user_only'),
                      's': T('d_n_skills', n=len(user)), 'd': T('d_user_only_d', names=names_list(user)), 'to': []})
    if model:
        nodes[0]['to'] = nodes[0]['to'] + ['otomatis']
        nodes.append({'id': 'otomatis', 'x': 260, 'y': 144 if user else 80, 'w': 200, 'h': 70, 'fill': '#DCD1F6',
                      't': T('d_you_or_agent'), 's': T('d_n_skills', n=len(model)),
                      'd': T('d_none_dmi', names=names_list(model)), 'to': []})
    return nodes


def node_js(n):
    keys = ['id', 'x', 'y', 'w', 'h', 'fill', 't', 's', 'd', 'to']
    extra = []
    if n.get('dash'):
        extra.append('dash:%s' % js(n['dash']))
    if n.get('src'):
        extra.append('src:%s' % js(n['src']))
    return '  {' + ','.join('%s:%s' % (k, js(n[k])) for k in keys) + ((',' + ','.join(extra)) if extra else '') + '}'


def tasks_js(tasks):
    out = []
    for tk in tasks:
        steps = ',\n  '.join('{n:%s,w:%s}' % (js(s['n']), js(s['w'])) for s in tk['steps'])
        extra = ',src:%s' % js(tk['src']) if tk.get('src') else ''
        out.append('{id:%s,l:%s,\n p:%s,\n steps:[\n  %s\n ]%s}' % (js(tk['id']), js(tk['l']), js(tk['p']), steps, extra))
    return '[\n' + ',\n'.join(out) + '\n]'


def scn_js(scn):
    out = []
    for s in scn:
        steps = ',\n'.join('  {n:%s,sk:%s,a:%s,p:%s,d:%s,o:%s%s}' % (
            js(st['n']), js(st['sk']), js(st['a']), js(st['p']), js(st['d']), js(st['o']),
            (',src:%s' % js(st['src'])) if st.get('src') else '') for st in s['steps'])
        extra = ',\n src:%s' % js(s['src']) if s.get('src') else ''
        out.append('{t:%s,\n out:%s%s,\n steps:[\n%s\n ]}' % (js(s['t']), js(s['out']), extra, steps))
    return '[\n' + ',\n'.join(out) + '\n]'


# ---------- localize sourced text ----------
CODE_RX = re.compile(r'^(?:/[\w:.-]+|npx|npm|pnpm|yarn|bunx|pipx?|uvx|brew|git|curl|cp|claude|codex|gemini|cline|agent|openskills|\$)\b')


def is_code(v):
    """A command or slash call that is copied as is (not prose)."""
    t = re.sub(r'^\s*[>$]\s*', '', str(v or '')).strip().strip('`')
    return bool(CODE_RX.match(t)) and len(t.split()) <= 12 and not re.search(r'[a-z]\. [A-Z]', t)


def hint(v, n=90):
    return cap(re.sub(r'[{}*`_#>]', '', clean(str(v))), n)


def localize(rows, life, tasks, scn, opts, edges):
    """Sourced text is evidence, not page copy. Prompts must be real prompts in the page language, and every
    explanation must be in the page language. A command stays as is; anything else becomes TODO-TEXT that names
    the language and the excerpt to work from. English pages keep explanations quoted from the docs, but prompts
    that are doc paragraphs are still replaced."""
    lang = S.get('_lang', 'en')
    en = lang.split('-')[0] == 'en'
    if not en:
        for r in rows:
            r['x'] = ''  # the quoted English description would be English prose in this view

    def prompt(v, where):
        if not v or str(v).startswith('{{') or is_code(v):
            return v
        return todo('copyable prompt in %s that a user would type, for %s; base it on: %s' % (lang, where, hint(v)))

    def prose(v, where):
        if en or not v or str(v).startswith('{{') or is_code(v):
            return v
        return todo('write in %s (%s): %s' % (lang, where, hint(v)))
    for r in rows:
        if r.get('i'):
            r['i'] = prompt(r['i'], r['n'])
        if not en and r.get('t') and not str(r['t']).startswith('{{'):
            r['t'] = todo('when to use %s, in %s; base it on: %s' % (r['n'], lang, hint(r['t'])))
        for e in r.get('ex') or []:
            e['i'] = prompt(e.get('i'), r['n'] + ' extra example')
            e['o'] = [prose(x, 'expected output') for x in (e.get('o') or [])]
        for o in r.get('opts') or []:
            o['d'] = prose(o.get('d'), 'what ' + str(o.get('n')) + ' does')
        for e in r.get('edges') or []:
            e['t'] = prose(e.get('t'), 'edge case title')
            e['d'] = prose(e.get('d'), 'edge case')
    for n in life:
        for k in ('t', 'd'):
            n[k] = prose(n.get(k), 'flow node')
    for tk in tasks:
        tk['l'] = prose(tk.get('l'), 'picker situation')
        tk['p'] = prompt(tk.get('p'), 'picker situation')
        for st in tk.get('steps') or []:
            st['w'] = prose(st.get('w'), 'reason for the step')
    for sc in scn:
        sc['t'] = prose(sc.get('t'), 'scenario title')
        sc['out'] = prose(sc.get('out'), 'scenario output')
        for st in sc.get('steps') or []:
            st['p'] = prompt(st.get('p'), 'scenario step')
            for k in ('a', 'd', 'o'):
                st[k] = prose(st.get(k), 'scenario step')
    for o in opts:
        o['d'] = prose(o.get('d'), 'what ' + str(o.get('n')) + ' does')
    for e in edges:
        e['t'] = prose(e.get('t'), 'edge case title')
        e['d'] = prose(e.get('d'), 'edge case')


# ---------- write ----------
def sub1(text, old, new, label):
    if old not in text:
        raise SystemExit('template changed: %s not found' % label)
    return text.replace(old, new, 1)


def rx1(text, pattern, repl, label, flags=re.S):
    new, k = re.subn(pattern, lambda m: repl, text, count=1, flags=flags)
    if not k:
        raise SystemExit('template changed: %s not found' % label)
    return new


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--census', required=True)
    ap.add_argument('--repo', help='folder repo (default: root di census)')
    ap.add_argument('--out', required=True)
    ap.add_argument('--slug', help='owner/repo for the page text')
    ap.add_argument('--lang', default='en', help='page language code (en, id, ja, ...); default en')
    ap.add_argument('--locale-file', help='full translated copy of assets/locales/en.json, for a language with no shipped table')
    ap.add_argument('--default-lang', help='language the page opens in (default: the first of --langs)')
    ap.add_argument('--single', action='store_true', help='with --lang: only that language, no English partner')
    ap.add_argument('--langs', help='comma list of page languages; default en,id (bilingual, en first = default)')
    ap.add_argument('--src-sub', help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    load_locale(a.lang, a.locale_file)
    census = json.loads(Path(a.census).read_text(encoding='utf8'))
    repo = Path(a.repo or census['root'])
    if not repo.is_dir():
        raise SystemExit('repo folder not found: %s (pass --repo)' % repo)
    skills = census['skills']
    if not skills:
        raise SystemExit('census contains no skills')
    out = Path(a.out)
    src = (out / 'src' / a.src_sub) if a.src_sub else (out / 'src')
    if src.exists():
        raise SystemExit('%s already exists; delete it or pick another folder (so manual edits are not overwritten)' % src)
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(TEMPLATE, src)
    (out / 'census.json').write_text(json.dumps(census, ensure_ascii=False, indent=1), encoding='utf8')

    rname = (census.get('readme') or {}).get('files') or ['README.md']
    readme = rd(repo / rname[0]) if (census.get('readme') or {}).get('files') else ''
    slug = slug_of(census, a.slug)
    git = census.get('git') or {}
    commit = (git.get('head') or '')[:7]
    tag = sh(repo, 'describe', '--tags', '--abbrev=0')
    ver = tag or T('d_no_tag')
    date = wib(git['date']) if git.get('date') else T('d_no_date')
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
    sourced = sourced_draft(repo, census, [r['n'] for r in rows], T, todo, cap, rows=rows)
    mode = sourced['mode']
    if mode == 'single-skill':
        cats[0]['name'] = rows[0]['n']
        for c in cats[1:]:
            if not c['idx']:
                c['name'] = c['id']
    if sourced.get('life'):
        life = sourced['life']
    if sourced.get('rows'):
        rows = sourced['rows']
    sourced_tasks, sourced_scn = sourced.get('tasks') or [], sourced.get('scn') or []
    sourced_opts, sourced_edges = sourced.get('opts') or [], sourced.get('edges') or []
    source_list = sourced.get('source_list') or rname[0]
    localize(rows, life, sourced_tasks, sourced_scn, sourced_opts, sourced_edges)

    # --- data1.js
    d1 = (src / 'data1.js').read_text(encoding='utf8')
    cats_js = 'var CATS=[\n' + ',\n'.join('  {id:%s,name:%s,mk:%s}' % (js(c['id']), js(c['name']), js(str(j + 1))) for j, c in enumerate(cats)) + '\n];'
    d1 = rx1(d1, r'var CATS=\[.*?\n\];', cats_js, 'CATS')
    d1 = rx1(d1, r'var INV=\{.*?\n\};', 'var INV={\n  user:{t:%s,c:"invu"},\n  model:{t:%s,c:"invm"}\n};' % (js(T('d_inv_user')), js(T('d_inv_model'))), 'INV')
    d1 = rx1(d1, r'var CALL_PREFIX="[^"]*";', 'var CALL_PREFIX=%s;' % js(prefix), 'CALL_PREFIX')
    d1 = rx1(d1, r'var PICKER_NOTE="[^"]*";', 'var PICKER_NOTE=%s;' % js(T('d_picker_note')), 'PICKER_NOTE')
    if 'var MODE=' in d1:
        d1 = rx1(d1, r'var MODE="[^"]*";', 'var MODE=%s;' % js(mode), 'MODE')
    else:
        d1 = d1.replace('var CALL_PREFIX=', 'var MODE=%s;\nvar CALL_PREFIX=' % js(mode), 1)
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
    if sourced_tasks:
        tasks = 'var TASKS=' + tasks_js(sourced_tasks) + ';'
    else:
        s1 = rows[0]['n']
        tasks = 'var TASKS=[\n{id:"tugas-1",l:%s,\n p:%s,\n steps:[\n  {n:%s,w:%s}\n ]}\n];' % (
            js(todo('situation 1 (continues the sentence in locale key pick_intro/rec_h3)')), js(todo('example prompt')), js(s1), js(todo('reason for the step')))
    d3 = rx1(d3, r'var TASKS=\[.*?\n\];', tasks, 'TASKS')
    if sourced_scn:
        scn = 'var SCN=' + scn_js(sourced_scn) + ';'
    else:
        s1, s2 = rows[0]['n'], rows[min(1, n - 1)]['n']
        stp = [(s1,)] + ([(s2,)] if s2 != s1 else [])
        steps = ',\n'.join('  {n:%s,sk:%s,a:%s,p:%s,d:%s,o:%s}' % (js(x[0]), js(x[0]), js(next(r['g'] or next(c['name'] for c in cats if c['id'] == r['c']) for r in rows if r['n'] == x[0])),
                                                           js(todo('prompt')), js(todo('explanation')), js(todo('illustrative output'))) for x in stp)
        scn = 'var SCN=[\n{t:%s,\n out:%s,\n steps:[\n%s\n ]}\n];' % (js(todo('scenario 1 title')), js(todo('final output sketch')), steps)
    d3 = rx1(d3, r'var SCN=\[.*?\n\];', scn, 'SCN')
    cheat = 'var CHEAT=[\n' + ',\n'.join('[%s,%s,%s,%s]' % (js(r['c']), js(todo('need: %s' % r['n'])), js(prefix + r['n']), js(todo('result: %s' % r['n']))) for r in rows) + '\n];'
    d3 = rx1(d3, r'var CHEAT=\[.*?\n\];', cheat, 'CHEAT')
    opts_decl = 'var OPTS=%s;\nvar EDGES=%s;' % (js(sourced_opts), js(sourced_edges))
    if re.search(r'var OPTS=', d3):
        d3 = re.sub(r'var OPTS=\[.*?\];\s*var EDGES=\[.*?\];', opts_decl, d3, count=1, flags=re.S)
    else:
        d3 = d3.rstrip() + '\n' + opts_decl + '\n'

    (src / 'data3.js').write_text(d3, encoding='utf8')

    # --- head.css.html
    hd = (src / 'head.css.html').read_text(encoding='utf8')
    plain = lambda s: re.sub(r'\{\{TODO-TEXT: ?|\}\}', '', s)
    hd = sub1(hd, '{{TITLE_TEXT}}', (T('d_title_single', slug=slug, name=rows[0]['n'], tag=todo('title tagline')) if mode=='single-skill' else T('d_title', slug=slug, n=n, tag=todo('title tagline'))), 'title')
    hd = sub1(hd, '{{META_DESCRIPTION}}', (T('d_meta_desc_single', slug=slug, name=rows[0]['n']) if mode=='single-skill' else T('d_meta_desc', slug=slug, n=n)), 'meta')
    hd = sub1(hd, '{{GROUPING NOTE}}', ('%s (%s)' % (msrc, flag)) if flag else msrc, 'GROUPING NOTE')
    for c in cats:
        hd = sub1(hd, '{{CAT_%s_NAME}}' % c['id'].upper(), plain(c['name']), 'CAT slot ' + c['id'])
    (src / 'head.css.html').write_text(hd, encoding='utf8')

    # --- body.html
    b = (src / 'body.html').read_text(encoding='utf8')
    params = {}
    b = sub1(b, '{{BRAND_NAME}}', esc(slug.split('/')[-1]), 'BRAND_NAME')
    params['skills'] = n
    b = rx1(b, r'<h1>.*?</h1>', '<h1>%s</h1>' % todo('hero title in the page language; marks allowed'), 'h1')
    b = rx1(b, r'<p class="lead"><b>\{\{REPO_SLUG\}\}</b>[^\n]*</p>', '<p class="lead"><b>%s</b> %s</p>' % (esc(slug), todo('lead, 2 to 3 sentences')), 'lead')
    btn = '<button class="copy" type="button">{{t:copy}}</button>'
    row = ('<li><b><span>%d.</span> %s</b>\n'
           '          <div class="cmd"><div class="row"><pre data-copy-src>%s</pre>' + btn + '</div></div>\n        </li>')
    steps_html = []
    picks = [c for c, h, i in cmds][:2]
    labels = [T('d_inst1'), T('d_inst2')]
    for k, c in enumerate(picks):
        steps_html.append(row % (k + 1, labels[k], esc(c)))
    if not picks:
        steps_html.append(row % (1, T('d_no_install'), todo('install command, or delete this step')))
    steps_html.append(row % (len(steps_html) + 1, todo('first use step'), todo('first prompt')))
    b = re.sub(r'(<ol class="steps"[^>]*>\n).*?(\n      </ol>)', lambda m: m.group(1) + '        ' + '\n        '.join(steps_html) + m.group(2), b, count=1, flags=re.S)
    sd = sorted({str(Path(s['path']).parent.parent) for s in skills})
    skills_dir = (sd[0] + '/') if len(sd) == 1 else T('d_dir_more')
    stat = lambda v, lab: '<div><b>%s</b><span>%s</span></div>' % (v, one('1 ' + lab)[2:] if v == 1 else lab)
    stats = '\n      '.join([stat(n, T('d_stat_dir', dir=esc(skills_dir))), stat(nc, T('d_stat_cmd')), stat(na, T('d_stat_agent')), stat(nh, T('d_stat_hook'))])
    b = re.sub(r'(<div class="stats">\n      ).*?(\n    </div>\n  </div>\n</section>)', lambda m: m.group(1) + stats + m.group(2), b, count=1, flags=re.S)
    b = sub1(b, '{{INSTALL_TITLE}}', T('d_install_title', k=len(tools)) if cmds else T('d_no_install'), 'INSTALL_TITLE')
    tnames = ', '.join(t['name'] for t in tools) if cmds else ''
    lp = T('d_install_lead', k=len(tools), names=esc(tnames)) if cmds else ''
    lp += T('d_repo_has', c=nc, a=na, h=nh) + todo('check tools the README names without steps')
    b = rx1(b, r'<p class="lead">\{\{INSTALL_PARAGRAPH[^\n]*</p>', '<p class="lead">%s</p>' % lp, 'INSTALL_PARAGRAPH')
    b = rx1(b, r'<h2>\{\{FLOW_TITLE\}\}:[^\n]*</h2>', '<h2>%s</h2>' % todo('flow title: highlighted phrase'), 'h2 flow')
    b = rx1(b, r'<p class="lead">\{\{FLOW_PARAGRAPH[^\n]*</p>', '<p class="lead">%s%s</p>' % ((T('d_flow_lead_single') if mode=='single-skill' else T('d_flow_lead_multi')), todo("flow paragraph: click a node to read the cited excerpt")), 'FLOW_PARAGRAPH')
    b = sub1(b, '{{FLOW_SUMMARY}}', ', '.join(plain(c['name']) for c in cats if c['idx']), 'FLOW_SUMMARY')
    cp = T('d_prefix_readme', p=esc(prefix)) if prefix else T('d_prefix_none')
    b = rx1(b, r'<p class="lead">\{\{INVOKE_PARAGRAPH[^\n]*</p>',
            '<p class="lead">%s%s</p>' % (cp, T('d_dmi_count', u=n_user, n=n)), 'invoke paragraph')
    layers = [(T('d_L_prefix'), T('d_spell_t'), (esc(prefix) + T('d_skill_name')) if prefix else T('d_type_name')),
              (T('d_L_user'), T('d_only_you'), T('d_users_list', u=n_user, names=esc(names_list([r for r in rows if r['inv'] == 'user']))) if n_user else T('d_no_limit')),
              (T('d_L_auto'), T('d_you_or_agent'), T('d_auto_n', k=n - n_user))]
    lay = '\n          '.join('<div class="layer"><span class="k">%s</span><b>%s</b><span>%s</span></div>' % l for l in layers)
    b = re.sub(r'(<div class="layers">\n          ).*?(\n        </div>)', lambda m: m.group(1) + lay + m.group(2), b, count=1, flags=re.S)
    b = sub1(b, '<div class="eyebrow">{{DIAGRAM INTRO SENTENCE}}</div>', '<div class="eyebrow">%s</div>' % todo('diagram intro sentence'), 'eyebrow')
    marks = ', '.join('<mark%s>%s</mark> (%d)' % ('' if j == 0 else ' class="m%d"' % (j + 1), esc(plain(c['name'])), len(c['idx'])) for j, c in enumerate(cats) if c['idx'])
    pet = T('d_map_single', name=esc(rows[0]['n']), src=esc(source_list)) if mode=='single-skill' else T('d_map', marks=marks, src=esc(msrc))
    if flag:
        pet += ' ' + todo('confirm the mapping: ' + flag)
    for dsc in census.get('discrepancies') or []:
        if dsc.get('kind') == 'skill_copies_collapsed':
            pet += ' ' + T('d_src_cite', p='%d identical skill copies collapsed' % len(dsc.get('items') or []))
            continue
        pet += ' %s: %s.' % (T('d_not_in_readme') if dsc.get('kind') == 'skill_not_in_readme' else esc(dsc.get('kind', T('d_diff'))), esc(', '.join(map(str, dsc.get('items', [])))))
    pet += T('d_ill_label')
    b = rx1(b, r'<p class="lead">\{\{COLOR_MAP_PARAGRAPH[^\n]*</p>', '<p class="lead">%s</p>' % pet, 'color map')
    kw = [r['n'] for r in rows[:3]] + [rows[0]['n']] * 3
    params.update({'k1': esc(kw[0]), 'k2': esc(kw[1]), 'k3': esc(kw[2])})
    b = sub1(b, '<h2>{{COUNT}} ', '<h2>%s ' % todo('scenario count'), 'COUNT')

    if mode == 'single-skill':
        b = b.replace('{{t:skills_h2}}', T('skills_h2_single', name=esc(rows[0]['n'])), 1)
        b = b.replace('{{t:btn_all}}', '{{t:btn_all_single}}')
        b = b.replace('{{t:pick_h2}}', '{{t:pick_h2_single}}')
        b = b.replace('{{t:pick_lead}}', '{{t:pick_lead_single}}')
        b = b.replace('{{t:scn_lead}}', '{{t:scn_lead_single}}')
    else:
        b = b.replace('{{t:scn_lead}}', '{{t:scn_lead_multi}}')
    if mode == 'single-skill':
        if 'href="#opsi"' not in b:
            b = b.replace('      <a href="#skenario">{{t:nav_scn}}</a>\n',
                          '      <a href="#skenario">{{t:nav_scn}}</a>\n      <a href="#opsi">{{t:nav_opts}}</a>\n', 1)
        if 'id="opsi"' not in b:
            opsi = (
                '<section id="opsi">\n  <div class="wrap">\n    <div class="sec-head">\n'
                '      <h2>{{t:opts_h2}}</h2>\n      <p class="lead">{{t:opts_lead}}</p>\n    </div>\n'
                '    <div id="optsFlags"></div>\n    <div id="optsEdges"></div>\n  </div>\n</section>\n'
            )
            b = b.replace('<section id="skenario">', opsi + '<section id="skenario">', 1)
    else:
        b = b.replace('      <a href="#opsi">{{t:nav_opts}}</a>\n', '')
        import re as _re
        b = _re.sub(r'<section id="opsi">.*?</section>\n', '', b, count=1, flags=_re.S)
    b = sub1(b, '{{CALL_SPELLING_NOTE}}', T('d_note_spell', p=esc(prefix)) if prefix else T('d_note_nospell'), 'CALL_SPELLING_NOTE')
    foot = '<footer data-commit="%s" data-census="census.json">' % esc(git.get('head') or '')
    b = sub1(b, '<footer>', foot, 'footer tag')
    b = rx1(b, r'<span>\{\{t:foot_src\}\}[^\n]*</span>',
            '<span>%s</span>' % T('foot_full', n=n, slug=esc(slug), ver=esc(ver), commit=commit or T('d_no_commit'), date=date, lic=esc(lic)), 'footer span')
    S['_params'] = params
    (src / 'body.html').write_text(b, encoding='utf8')

    for f in src.iterdir():
        if f.suffix in ('.html', '.js') and '{{PLACEHOLDER}}' in f.read_text(encoding='utf8'):
            f.write_text(f.read_text(encoding='utf8').replace('{{PLACEHOLDER}}', 'TODO-TEXT'), encoding='utf8')

    # --- locale.json: the UI strings build.py fills into the {{t:key}} tokens (d_* keys were consumed above)
    untr = [k for k in S.pop('_untranslated', []) if not k.startswith('d_')]
    loc = {'lang': a.lang, 'strings': {k: v for k, v in S.items() if not k.startswith('d_') and k != '_params'}, 'params': S.pop('_params'), 'untranslated': untr}
    if n == 1 and a.lang.split('-')[0] == 'en':
        loc['strings']['nav_skills'] = loc['strings']['nav_skills'].replace('{skills} skills', '{skills} skill')
    (src / 'locale.json').write_text(json.dumps(loc, ensure_ascii=False, indent=1) + '\n', encoding='utf8')

    # --- check: no plain placeholders may remain, only TODO-TEXT
    total, per = 0, {}
    for f in sorted(src.iterdir()):
        if f.suffix in ('.html', '.js'):
            t = f.read_text(encoding='utf8')
            allph = re.findall(r'\{\{[^}]+\}\}', t)
            allph = [p for p in allph if not p.startswith('{{t:')]
            # only template slots ({{UPPER_CASE}}) count; braces quoted from the repo ({{ x: 100 }}) are content
            bad = [p for p in allph if re.match(r'^\{\{[A-Z][A-Z0-9_ ]*\}\}$', p)]
            if bad:
                raise SystemExit('draft_data bug: unhandled placeholder in %s: %s' % (f.name, bad[:3]))
            per[f.name] = len(allph)
            total += len(allph)
    print('draft written to %s (lang %s, mode %s)' % (src, a.lang, mode))
    print('census.json saved at %s (update baseline; commit %s)' % (out / 'census.json', commit or '-'))
    print('skills %d (user-only: %d) | commands %d | agents %d | hooks %d | install methods %d' % (n, n_user, nc, na, nh, len(tools)))
    print('categories: %s' % '; '.join('%s=%d' % (plain(c['name']), len(c['idx'])) for c in cats))
    print('mapping source: %s%s' % (msrc, ' [FLAG: %s]' % flag if flag else ''))
    print('sourced flow nodes %d | scenarios %d | opts %d | edges %d' % (len(life), len(sourced_scn), len(sourced_opts), len(sourced_edges)))
    print('TODO-TEXT left: %d  (%s)' % (total, ', '.join('%s %d' % kv for kv in per.items() if kv[1])))
    print('next: replace every TODO-TEXT in the page language (grep -rn "TODO-TEXT" %s), then build.py, verify.py' % src)


def run():
    """Languages for one page.
    No language asked: --langs en,id, default en.
    One language asked (--lang ru): ru first and default, plus en (the switch shows RU and EN). --single keeps only that one.
    Several asked (--langs id,en,ru,ja,de): all of them, default = --default-lang or the first.
    Shipped tables: en, id. Any other code is drafted from English and marked untranslated in src/<lang>/locale.json."""
    argv = sys.argv[1:]
    if '-h' in argv or '--help' in argv:
        return main(argv)
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument('--langs'); p.add_argument('--lang'); p.add_argument('--out'); p.add_argument('--locale-file')
    p.add_argument('--default-lang'); p.add_argument('--single', action='store_true')
    k, _ = p.parse_known_args(argv)
    if k.langs:
        langs = [x.strip() for x in k.langs.split(',') if x.strip()]
    elif k.lang:
        langs = [k.lang] if k.single else ([k.lang, 'en'] if k.lang.split('-')[0] != 'en' else ['en', 'id'])
    else:
        langs = ['en', 'id']
    langs = list(dict.fromkeys(langs))
    if k.default_lang:
        if k.default_lang not in langs:
            langs.insert(0, k.default_lang)
        langs = [k.default_lang] + [x for x in langs if x != k.default_lang]
    rest, skip = [], False
    for x in argv:
        if skip:
            skip = False
            continue
        if x in ('--langs', '--lang', '--locale-file', '--default-lang'):
            skip = True
            continue
        if x == '--single' or x.startswith(('--langs=', '--lang=', '--locale-file=', '--default-lang=')):
            continue
        rest.append(x)
    shipped = {q.stem for q in LOCALES.glob('*.json')}
    for l in langs:
        extra = ['--locale-file', k.locale_file] if (k.locale_file and l.split('-')[0] not in shipped) else []
        main(rest + ['--lang', l, '--src-sub', l] + extra)
    sd = Path(k.out) / 'src'
    for f in ('build.py', 'boot.js'):
        shutil.copy(TEMPLATE / f, sd / f)
    (sd / 'langs.json').write_text(json.dumps(langs) + '\n', encoding='utf8')
    print('languages: %s (default %s). Fill TODO-TEXT in every src/<lang>/ folder, each fully in its own language '
          '(prompts too; only code, commands, flags, paths and skill names stay as they are), then: python3 %s' % (', '.join(langs), langs[0], sd / 'build.py'))


if __name__ == '__main__':
    run()
