#!/usr/bin/env python3
"""Sourced flow, examples, and scenarios for a cheatsheet draft.

Used by draft_data.py for both single-skill and multi-skill repos. Everything
this module puts in the page data is quoted or copied from a repo file and
carries that file's path in a `src` field. It does not invent commands,
prompts, flags, or numbers. If a slot cannot be filled from the docs, it
leaves a {{TODO-TEXT}} that names the source file the agent should read.

Budgets (also enforced by verify.py):
  single-skill: 5 flow nodes (trigger, inputs, phases, outputs, verify),
                6 to 10 scenarios, options and edge cases on the page.
  multi-skill:  4 to 6 overall flow steps, 3 to 5 cross-skill scenarios,
                each closed card shows one-line purpose plus one prompt,
                at most 3 extra examples plus options/edges in the
                collapsed card body.
"""
import re
from pathlib import Path

MIN_SCENARIOS = {'single-skill': 6, 'multi-skill': 3}
MAX_SCENARIOS = {'single-skill': 10, 'multi-skill': 5}
MIN_FLOW_NODES = {'single-skill': 5, 'multi-skill': 4}
MAX_FLOW_NODES = {'single-skill': 5, 'multi-skill': 6}
MAX_EXTRAS = {'single-skill': 6, 'multi-skill': 3}
MAX_CARD_VISIBLE = 320

STAGE_IDS = [
    ('trigger', 'd_flow_trigger', '#FFE8A3'),
    ('inputs', 'd_flow_inputs', '#BCDCF7'),
    ('phases', 'd_flow_phases', '#C3EBD2'),
    ('outputs', 'd_flow_outputs', '#F8CBDC'),
    ('verify', 'd_flow_verify', '#DCD1F6'),
]
PASTEL = ['#FFE8A3', '#BCDCF7', '#C3EBD2', '#F8CBDC', '#DCD1F6']

HEAD_STAGE = [
    ('trigger', re.compile(r'trigger|when to use|use when|why (this|the) skill|activat|invoke when|who (can|should)|getting started', re.I)),
    ('inputs', re.compile(r'^(input|inputs|arguments?|parameters?|prereq|what you (need|provide|pass)|context)\b', re.I)),
    ('phases', re.compile(r'how it works|how (this|the) skill works|workflow|flow|steps?|phases?|process|pipeline|procedure|walkthrough|how (?:the )?skills (?:work|chain|fit)|typical (path|flow)', re.I)),
    ('outputs', re.compile(r'^(output|outputs|result|results|what you get|deliverable|return value)s?\b', re.I)),
    ('verify', re.compile(r'verify|validat|check(?:ing)? (the )?(result|install|setup)|test(?:ing)? your|success|done when|acceptance|confirm', re.I)),
]
HEAD_EXAMPLE = re.compile(r'example|usage|scenario|use case|quick start|common tasks?|prompt|demo|cookbook|recipe|minimal example', re.I)
HEAD_FLAG = re.compile(r'option|flag|parameter|config|setting|cli|argument|helpers?', re.I)
HEAD_EDGE = re.compile(r'edge|limit|caveat|warning|troubleshoot|faq|pitfall|known issue|constraint|gotcha|common (problem|mistake)', re.I)
HEAD_SKIP = re.compile(r'^(license|contributing|changelog|credits?|acknowledg|sponsors?|learn more|see also|table of contents|toc)$', re.I)
HEAD_FLOW = re.compile(r'how it works|workflow|flow|pipeline|lifecycle|getting started|typical (path|flow)|using the skills|skill (map|chain|order)|official (map|order)', re.I)

FENCE = re.compile(r'```([^\n]*)\n(.*?)```', re.S)
FLAG_TOKEN = re.compile(r'(?:^|[\s,;|`])(--[A-Za-z][\w-]+|-[A-Za-z]\b)')
PROMPTISH = re.compile(
    r'^(please |can you |could you |help me |i (want|need|am|have|would)|write |create |build |make |fix |add |explain |turn |generate |review |test |open |navigate |go to |visit |check |validate |take a |run |use |show |design |polish |audit |review )',
    re.I,
)
INSTALLISH = re.compile(r'^(npx |npm |pnpm |yarn |bunx |pip |pipx |uvx |brew |git clone|claude plugin|/plugin |curl |wget )', re.I)
LIST_ITEM = re.compile(r'^\s*(?:[-*+]|\d+[.)])\s+(.*)$')


def rd(path):
    try:
        return Path(path).read_text(encoding='utf8', errors='replace')
    except Exception:
        return ''


def clean_heading(s):
    s = re.sub(r'[`*_\[\]]', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def excerpt(text, n=320):
    t = re.sub(r'\s+', ' ', (text or '').strip())
    if len(t) <= n:
        return t
    return t[:n - 3].rstrip() + '...'


def oneline(text, n=140):
    return excerpt(re.sub(r'\s+', ' ', (text or '').strip()), n)


def parse_sections(text):
    lines = (text or '').splitlines()
    sections = [{'title': '(top)', 'level': 0, 'start': 1, 'buf': []}]
    for i, ln in enumerate(lines, 1):
        m = re.match(r'^(#{1,6})\s+(.*)$', ln)
        if m:
            sections.append({'title': clean_heading(m.group(2)), 'level': len(m.group(1)), 'start': i, 'buf': []})
        else:
            sections[-1]['buf'].append(ln)
    out = []
    for s in sections:
        body = '\n'.join(s['buf']).strip()
        if not body and s['title'] == '(top)':
            continue
        blocks = [{'lang': m.group(1).strip(), 'code': m.group(2).strip()} for m in FENCE.finditer(body) if m.group(2).strip()]
        items = []
        for ln in s['buf']:
            im = LIST_ITEM.match(ln)
            if im and im.group(1).strip():
                items.append(im.group(1).strip())
        paras = []
        buf = []
        for ln in s['buf']:
            if ln.strip().startswith('```') or LIST_ITEM.match(ln) or re.match(r'^#{1,6}\s', ln) or not ln.strip():
                if buf:
                    paras.append(' '.join(buf))
                    buf = []
                continue
            buf.append(ln.strip())
        if buf:
            paras.append(' '.join(buf))
        out.append({'title': s['title'], 'level': s['level'], 'start': s['start'], 'body': body,
                    'blocks': blocks, 'items': items, 'paras': paras})
    return out


def load_sources(repo, census):
    repo = Path(repo)
    items = list(census.get('source_files') or [])
    out = []
    for it in items:
        p = it.get('path')
        if not p:
            continue
        text = rd(repo / p)
        if not text.strip():
            continue
        rec = dict(it)
        rec['text'] = text
        rec['sections'] = parse_sections(text)
        out.append(rec)
    return out


def look_like_prompt(text):
    t = (text or '').strip()
    if not t or len(t) > 800:
        return False
    if t.count('\n') > 8:
        return False
    if INSTALLISH.match(t) or t.startswith('#!') or re.match(r'^(import |from |const |let |var |def |class |function )', t):
        return False
    if t.startswith('$ '):
        return False
    first = t.split('\n', 1)[0].strip().strip('"\'')
    if PROMPTISH.match(first):
        return True
    if ' ' in first and not first.startswith('{') and not first.startswith('[') and not first.startswith('<'):
        if re.search(r'[.?!]$', first):
            return True
    return False


def pick_prompt(section):
    for b in section.get('blocks') or []:
        code = b['code'].strip()
        lang = (b.get('lang') or '').lower()
        quotes = re.findall(r'"([^"]{8,400})"', code)
        if quotes:
            return quotes[0]
        if lang in ('bash', 'sh', 'shell', 'zsh', 'console', 'powershell'):
            line = re.sub(r'^\s*[\$>]\s*', '', code.split('\n', 1)[0]).strip()
            if not INSTALLISH.match(line) and not line.startswith('npm run') and look_like_prompt(line):
                return line
            continue
        if look_like_prompt(code) or lang in ('text', 'txt', 'markdown', 'md', 'prompt', ''):
            if look_like_prompt(code) or (code.count('\n') <= 4 and not INSTALLISH.match(code) and not re.match(r'^(import |const |def |class )', code)):
                if not INSTALLISH.match(code) and not re.search(r'\b(package\.json|node_modules)\b', code) and len(code) < 600:
                    if not re.search(r'^[├└│]', code, re.M):
                        if look_like_prompt(code) or (lang in ('text', 'txt', 'prompt') and ' ' in code):
                            return code
    for p in section.get('paras') or []:
        m = re.search(r'["\u201c\u201d\']([^"\u201c\u201d\']{12,400})["\u201c\u201d\']', p)
        if m and look_like_prompt(m.group(1)):
            return m.group(1)
        if look_like_prompt(p) and len(p) < 400:
            return p
    return ''


def section_stage(title):
    t = title.strip()
    if t == '(top)' or HEAD_SKIP.search(t):
        return None
    for name, rx in HEAD_STAGE:
        if rx.search(t):
            return name
    return None


def prefer_src(sources):
    return next((s['path'] for s in sources if s.get('kind') == 'readme'), (sources[0]['path'] if sources else 'README.md'))


def collect_stage_text(sources):
    found = {k: [] for k, _, _ in STAGE_IDS}
    for src in sources:
        for sec in src['sections']:
            st = section_stage(sec['title'])
            if not st:
                continue
            text = ' '.join(sec['paras'][:3]) or excerpt(sec['body'], 400)
            if not text and not sec['items']:
                continue
            found[st].append({'src': src['path'], 'title': sec['title'], 'text': excerpt(text, 420), 'items': sec['items'][:12]})
    return found


def layout_row(n, y=68, w=156, h=70, width=900):
    """Evenly space n nodes on one row inside a 900-wide viewBox."""
    n = max(1, n)
    gap = 16
    usable = width - 32
    tw = min(w, (usable - gap * (n - 1)) // n)
    total = n * tw + (n - 1) * gap
    x0 = 16 + max(0, (usable - total) // 2)
    return [{'x': x0 + i * (tw + gap), 'y': y, 'w': tw, 'h': h} for i in range(n)]


def build_life_single(sources, skill_name, T, todo, cap):
    found = collect_stage_text(sources)
    phase_hits = found.get('phases') or []
    phase_items = phase_hits[0]['items'] if phase_hits else []
    phase_src = phase_hits[0]['src'] if phase_hits else ''
    nodes, prev = [], None
    box = layout_row(5)
    for i, (key, loc, fill) in enumerate(STAGE_IDS):
        hits = found[key]
        title = T(loc)
        if hits:
            h = hits[0]
            detail = h['text']
            if h['items'] and key == 'phases':
                detail = ' '.join('%d. %s' % (j + 1, re.sub(r'\s+', ' ', it)[:80]) for j, it in enumerate(h['items'][:8]))
            src = h['src']
            sub = cap(h['title'], 28) if h['title'] != '(top)' else cap(src, 28)
        elif key == 'inputs' and phase_items:
            detail = excerpt(phase_items[0], 320)
            src = phase_src
            sub = cap('How It Works', 28)
        elif key == 'outputs' and phase_items:
            detail = excerpt(phase_items[-1], 320)
            src = phase_src
            sub = cap('How It Works', 28)
        elif key == 'verify' and phase_items:
            # last step often includes how you see the result
            detail = excerpt(phase_items[-1], 320)
            src = phase_src
            sub = cap('How It Works', 28)
        else:
            prefer = prefer_src(sources)
            detail = todo('explain the %s stage of %s from %s or other docs (do not invent)' % (key, skill_name, prefer))
            src = todo('source file path for the %s stage' % key)
            sub = skill_name
        nid = key
        node = dict(box[i], id=nid, fill=fill, t=title, s=sub, d=detail, to=[], src=src)
        if prev:
            prev['to'] = [nid]
        nodes.append(node)
        prev = node
    return nodes


def mention_skills(text, names):
    hits = []
    for n in names:
        if len(n) < 3:
            continue
        if re.search(r'(?<![\w-])' + re.escape(n) + r'(?![\w-])', text, re.I):
            hits.append(n)
    return hits


def build_life_multi(sources, skill_names, T, todo, cap):
    """4 to 6 overall steps for how the skills chain together, sourced from README/docs."""
    steps = []
    for src in sources:
        for sec in src['sections']:
            if not HEAD_FLOW.search(sec['title']) and src.get('kind') != 'readme':
                continue
            if HEAD_SKIP.search(sec['title']):
                continue
            items = sec['items']
            if len(items) >= 3:
                for it in items:
                    steps.append({
                        't': cap(re.sub(r'[*`_]', '', it).split('.')[0], 28),
                        'd': excerpt(it, 320),
                        's': cap(', '.join(mention_skills(it, skill_names)[:3]) or src['path'], 28),
                        'src': src['path'],
                    })
                break
            # subheadings under a flow section as steps
        if steps:
            break
    if not steps:
        # README subheadings that mention at least one skill, in order, as a loose map
        for src in sources:
            if src.get('kind') != 'readme':
                continue
            for sec in src['sections']:
                if sec['title'] in ('(top)',) or HEAD_SKIP.search(sec['title']) or HEAD_FLAG.search(sec['title']):
                    continue
                if HEAD_EXAMPLE.search(sec['title']) or re.search(r'install|license|contribut', sec['title'], re.I):
                    continue
                sk = mention_skills(sec['title'] + ' ' + ' '.join(sec['paras'][:2]), skill_names)
                if not sk and not HEAD_FLOW.search(sec['title']):
                    continue
                steps.append({
                    't': cap(sec['title'], 28),
                    'd': excerpt(' '.join(sec['paras'][:2]) or sec['body'], 320),
                    's': cap(', '.join(sk[:3]) or src['path'], 28),
                    'src': src['path'],
                })
            break

    lo, hi = MIN_FLOW_NODES['multi-skill'], MAX_FLOW_NODES['multi-skill']
    prefer = prefer_src(sources)
    if len(steps) > hi:
        steps = steps[:hi]
    while len(steps) < lo:
        k = len(steps) + 1
        steps.append({
            't': todo('flow step %d title from %s (how the skills chain; do not invent)' % (k, prefer)),
            'd': todo('flow step %d explanation from %s or docs/' % (k, prefer)),
            's': todo('skills involved in step %d, from %s' % (k, prefer)),
            'src': todo('source file path for flow step %d' % k),
        })

    box = layout_row(len(steps))
    nodes, prev = [], None
    for i, st in enumerate(steps):
        nid = 'f%d' % (i + 1)
        node = dict(box[i], id=nid, fill=PASTEL[i % 5], t=st['t'], s=st['s'], d=st['d'], to=[], src=st['src'])
        if prev:
            prev['to'] = [nid]
        nodes.append(node)
        prev = node
    return nodes


def iter_example_sections(sources, skill_kind_only=False):
    for src in sources:
        kind = src.get('kind') or ''
        if skill_kind_only and kind not in ('skill', 'examples', 'docs', 'readme'):
            continue
        for sec in src['sections']:
            title = sec['title']
            if title == '(top)' or HEAD_SKIP.search(title):
                continue
            if re.search(r'install|marketplace|download release|plugin wrapper|structure|contribut|changelog|license|dependencies|what is a skill|learn more|features\b|why this', title, re.I) and not HEAD_EXAMPLE.search(title):
                continue
            if re.search(r'(^|/)(CHANGELOG|CONTRIBUTING|CODE_OF_CONDUCT|SECURITY|PULL_REQUEST_TEMPLATE)(\.|$)', src['path'], re.I):
                continue
            is_ex = bool(HEAD_EXAMPLE.search(title)) or kind == 'examples'
            if not sec['blocks'] and not sec['paras'] and not sec['items']:
                continue
            if not is_ex and not pick_prompt(sec):
                continue
            if not is_ex and not sec['blocks']:
                continue
            yield src, sec, is_ex


def build_scenarios(sources, skill_names, mode, T, todo, cap):
    lo, hi = MIN_SCENARIOS[mode], MAX_SCENARIOS[mode]
    primary = skill_names[0]
    seen, scn, tasks = set(), [], []
    for src, sec, is_ex in iter_example_sections(sources):
        prompt = pick_prompt(sec)
        if not prompt:
            if not is_ex:
                continue
            prompt = todo('exact prompt to type, copied from %s (%s)' % (src['path'], sec['title']))
        key = (sec['title'].lower(), prompt if not str(prompt).startswith('{{') else src['path'] + str(sec['start']))
        if key in seen:
            continue
        seen.add(key)
        involved = mention_skills(sec['title'] + ' ' + sec['body'][:800] + ' ' + str(prompt), skill_names) or [primary]
        if mode == 'multi-skill':
            # prefer cross-skill cases; still accept a strong single-skill example
            pass
        title = cap(sec['title'], 48) if sec['title'] != '(top)' else cap(T('d_ex_from', p=src['path']), 48)
        expl = ' '.join(sec['paras'][:2]) or excerpt(sec['body'], 280)
        if not expl or expl.startswith('```'):
            expl = todo('short explanation of this case, from %s' % src['path'])
        out = excerpt(sec['blocks'][-1]['code'], 400) if len(sec['blocks']) >= 2 else todo(
            'illustrative output for this case, based on %s (do not invent APIs)' % src['path'])
        steps = []
        for j, name in enumerate(involved[:4] or [primary]):
            steps.append({
                'n': name, 'sk': name, 'a': cap(src['path'], 36),
                'p': prompt if j == 0 else todo('follow-up prompt for %s in this case, from %s' % (name, src['path'])),
                'd': excerpt(expl, 400) if not str(expl).startswith('{{') else expl,
                'o': out, 'src': src['path'],
            })
        scn.append({'t': title, 'out': out, 'src': src['path'], 'steps': steps})
        tasks.append({
            'id': 'case-%d' % (len(tasks) + 1),
            'l': cap(sec['title'] if sec['title'] != '(top)' else title, 80),
            'p': prompt,
            'src': src['path'],
            'steps': [{'n': name, 'w': excerpt(expl, 200) if not str(expl).startswith('{{') else expl} for name in involved[:4]],
        })
        if len(scn) >= hi:
            break

    prefer = prefer_src(sources)
    while len(scn) < lo:
        k = len(scn) + 1
        scn.append({
            't': todo('scenario %d title from %s or docs/' % (k, prefer)),
            'out': todo('illustrative output for scenario %d, based on %s' % (k, prefer)),
            'src': todo('source file path for scenario %d' % k),
            'steps': [{
                'n': primary, 'sk': primary, 'a': '',
                'p': todo('exact prompt to type for scenario %d, copied from %s or docs/' % (k, prefer)),
                'd': todo('explanation for scenario %d from the cited file' % k),
                'o': todo('illustrative output for scenario %d' % k),
                'src': todo('source file path for scenario %d' % k),
            }],
        })
        tasks.append({
            'id': 'case-%d' % k,
            'l': todo('situation %d from %s (finishes the picker sentence)' % (k, prefer)),
            'p': todo('exact prompt to type for situation %d, from %s' % (k, prefer)),
            'src': todo('source file path for situation %d' % k),
            'steps': [{'n': primary, 'w': todo('reason for situation %d, from the cited file' % k)}],
        })
    return scn, tasks


def examples_from_skill_file(src, max_n):
    """Up to max_n prompts from one skill's own docs."""
    out = []
    for sec in src.get('sections') or []:
        p = pick_prompt(sec)
        if not p:
            continue
        o = ''
        if len(sec['blocks']) >= 2:
            o = excerpt(sec['blocks'][-1]['code'], 280)
        out.append({'i': p, 'o': [o] if o else [], 'src': src['path']})
        if len(out) >= max_n:
            break
    return out


def flags_and_edges_from(src, todo):
    opts, edges = [], []
    seen_f, seen_e = set(), set()
    for sec in src.get('sections') or []:
        title = sec['title']
        if HEAD_SKIP.search(title):
            continue
        if HEAD_FLAG.search(title) or FLAG_TOKEN.search(sec['body']):
            text = sec['body']
            for tok in FLAG_TOKEN.findall(text):
                if tok in seen_f:
                    continue
                desc = ''
                for ln in text.splitlines():
                    if tok in ln:
                        desc = excerpt(re.sub(r'[`|]', '', ln).strip(), 200)
                        break
                opts.append({'n': tok, 'd': desc or todo('what %s does, from %s' % (tok, src['path'])), 'src': src['path']})
                seen_f.add(tok)
            for it in sec['items']:
                m = re.match(r'[`*]{0,2}(--?[\w-]+|[A-Za-z][\w.-]{1,40})[`*]{0,2}\s*[:\-]\s*(.+)$', it)
                if not m:
                    m = re.match(r'[`*]{0,2}([A-Za-z][\w.-]{1,40})[`*]{0,2}\s*:\s*(.+)$', it)
                if not m:
                    continue
                name = m.group(1)
                if name.lower() in seen_f or len(name) < 2:
                    continue
                opts.append({'n': name, 'd': excerpt(m.group(2), 200), 'src': src['path']})
                seen_f.add(name.lower())
        if HEAD_EDGE.search(title):
            for it in (sec['items'] or sec['paras']):
                t = excerpt(it, 80)
                if not t or t.lower() in seen_e:
                    continue
                edges.append({'t': t, 'd': excerpt(it, 320), 'src': src['path']})
                seen_e.add(t.lower())
    return opts[:8], edges[:6]


def build_opts_page(sources, T, todo):
    """Page-level options and edges (single-skill mode)."""
    opts, edges = [], []
    for src in sources:
        o, e = flags_and_edges_from(src, todo)
        opts.extend(o)
        edges.extend(e)
    # unique by name/title
    seen, uo = set(), []
    for o in opts:
        k = o['n'].lower()
        if k in seen:
            continue
        seen.add(k)
        uo.append(o)
    seen, ue = set(), []
    for e in edges:
        k = e['t'].lower()
        if k in seen:
            continue
        seen.add(k)
        ue.append(e)
    return uo[:16], ue[:12]


def enrich_rows(rows, sources, mode, T, todo, cap):
    """Attach a visible prompt, extra examples, and per-skill options to each card."""
    by_skill = {}
    for src in sources:
        if src.get('kind') != 'skill':
            continue
        # path like skills/foo/SKILL.md -> name from census later
        by_skill.setdefault(src['path'], src)
    # also index by parent folder name
    by_dir = {}
    for src in sources:
        if src.get('kind') == 'skill':
            by_dir[Path(src['path']).parent.name] = src

    max_ex = 1 + MAX_EXTRAS[mode]  # 1 visible + extras
    out = []
    for r in rows:
        src = by_dir.get(r['n']) or next((s for s in sources if r['n'] in (s.get('path') or '')), None)
        examples = examples_from_skill_file(src, max_ex) if src else []
        # fall back to any sourced example that mentions this skill
        if not examples:
            for s, sec, _ in iter_example_sections(sources):
                if r['n'] not in (sec['title'] + sec['body']) and r['n'] != rows[0]['n']:
                    continue
                p = pick_prompt(sec)
                if p:
                    examples.append({'i': p, 'o': [], 'src': s['path']})
                if len(examples) >= max_ex:
                    break
        row = dict(r)
        if examples:
            visible = examples[0]
            # keep the visible prompt short so the closed card stays scannable
            row['i'] = oneline(visible['i'], 200)
            row['o'] = visible.get('o') or row.get('o') or []
            row['src'] = visible['src']
            extras = examples[1:1 + MAX_EXTRAS[mode]]
            if extras:
                row['ex'] = extras
        # one-line purpose: cap the summary placeholder or leave the TODO
        if not str(row.get('d', '')).startswith('{{'):
            row['d'] = oneline(row['d'], 140)
        if src:
            opts, edges = flags_and_edges_from(src, todo)
            if opts:
                row['opts'] = opts
            if edges:
                row['edges'] = edges
        out.append(row)
    return out


def draft(repo, census, skill_names, T, todo, cap, rows=None):
    mode = census.get('mode') or ('single-skill' if len(skill_names) == 1 else 'multi-skill')
    if mode not in ('single-skill', 'multi-skill'):
        mode = 'single-skill' if len(skill_names) == 1 else 'multi-skill'
    sources = load_sources(repo, census)
    if mode == 'single-skill':
        life = build_life_single(sources, skill_names[0], T, todo, cap)
        opts, edges = build_opts_page(sources, T, todo)
    else:
        life = build_life_multi(sources, skill_names, T, todo, cap)
        opts, edges = [], []
    scn, tasks = build_scenarios(sources, skill_names, mode, T, todo, cap)
    enriched = enrich_rows(rows or [], sources, mode, T, todo, cap) if rows is not None else []
    return {
        'mode': mode,
        'sources': sources,
        'life': life,
        'scn': scn,
        'tasks': tasks,
        'opts': opts,
        'edges': edges,
        'rows': enriched,
        'source_list': ', '.join(s['path'] for s in sources[:6]) or 'README.md',
    }
