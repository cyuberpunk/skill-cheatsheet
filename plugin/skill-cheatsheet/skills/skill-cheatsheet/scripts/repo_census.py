#!/usr/bin/env python3
"""Census of an agent-skill repo. Read-only; JSON to stdout.

Usage:
  python3 repo_census.py PATH_LOKAL
  python3 repo_census.py https://github.com/owner/repo [--keep DIR]   (shallow clone into a temp folder)
  also: --pretty (indent), --out FILE (save the JSON to a file)

Contents: HEAD commit, count and list of SKILL.md (name, description, disable-model-invocation, other keys,
line count, whether it has references/scripts/assets), commands, agents, hooks, manifests
(plugin.json, marketplace.json, package.json, ...), install hints from the README, and README-vs-folder gaps.
Gaps are hints to check by hand, not verdicts.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

SKIP = {'.git', 'node_modules', '.venv', '__pycache__', 'dist', 'build', 'tests', 'testdata', 'fixtures', '__tests__', 'vendor', 'coverage'}


def walk(root):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP]
        for f in fns:
            yield Path(dp) / f


def read(p):
    try:
        return Path(p).read_text(encoding='utf8', errors='replace')
    except Exception:
        return ''


def frontmatter(text):
    """Parser YAML sederhana: key: value, kutip, blok > | dan daftar. Mengembalikan (dict, ada_frontmatter)."""
    m = re.match(r'^---\s*\n(.*?)\n---\s*(?:\n|$)', text, re.S)
    if not m:
        return {}, False
    lines = m.group(1).split('\n')
    out, i = {}, 0
    while i < len(lines):
        ln = lines[i]
        km = re.match(r'^([A-Za-z0-9_.-]+)\s*:\s*(.*)$', ln)
        if not km:
            i += 1
            continue
        k, v = km.group(1), km.group(2).strip()
        if v in ('>', '|', '>-', '|-', '>+', '|+'):
            blk = []
            i += 1
            while i < len(lines) and (lines[i].startswith(' ') or lines[i].startswith('\t') or not lines[i].strip()):
                blk.append(lines[i].strip())
                i += 1
            v = (' ' if v.startswith('>') else '\n').join(x for x in blk if x != '' or v.startswith('|')).strip()
            out[k] = v
            continue
        if v == '':
            items = []
            j = i + 1
            while j < len(lines) and re.match(r'^\s+-\s+', lines[j]):
                items.append(re.sub(r'^\s+-\s+', '', lines[j]).strip())
                j += 1
            if items:
                out[k] = items
                i = j
                continue
        if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'':
            v = v[1:-1]
        lowered = v.lower()
        out[k] = True if lowered == 'true' else False if lowered == 'false' else v
        i += 1
    return out, True


def load_json(p):
    try:
        return json.loads(Path(p).read_text(encoding='utf8'))
    except Exception as e:
        return {'_parse_error': str(e)}


def git(root, *a):
    try:
        return subprocess.run(['git', '-C', str(root)] + list(a), capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:
        return ''


def census(root, under=None):
    root = Path(root).resolve()
    rel = lambda p: str(Path(p).relative_to(root))
    under_path = Path(under).as_posix().strip('/') if under else ''
    res = {'root': str(root), 'name': root.name, 'git': {}}
    res['git'] = {'head': git(root, 'rev-parse', 'HEAD'), 'remote': git(root, 'remote', 'get-url', 'origin'),
                  'date': git(root, 'log', '-1', '--format=%cI')}
    files = list(walk(root))

    # ---- skills
    skills = []
    def allowed(p):
        if not under_path:
            return True
        return rel(p) == under_path or rel(p).startswith(under_path + '/')
    for p in sorted(f for f in files if f.name == 'SKILL.md' and allowed(f)):
        text = read(p)
        fm, has = frontmatter(text)
        d = p.parent
        known = {'name', 'description', 'disable-model-invocation'}
        skills.append({
            'path': rel(p), 'dir': d.name,
            'name': fm.get('name'), 'description': fm.get('description'),
            'disable_model_invocation': fm.get('disable-model-invocation', None),
            'other_frontmatter': {k: v for k, v in fm.items() if k not in known},
            'has_frontmatter': has, 'lines': text.count('\n') + 1,
            'has_references': (d / 'references').is_dir(), 'has_scripts': (d / 'scripts').is_dir(),
            'has_assets': (d / 'assets').is_dir(),
            'extra_files': sorted(rel(f) for f in d.rglob('*') if f.is_file() and f.name != 'SKILL.md' and not (set(f.parts) & SKIP))[:12],
        })
    # collapse identical copies (the same skill mirrored into .cursor/, .claude/, plugin/, ...)
    from collections import defaultdict
    groups = defaultdict(list)
    for s in skills:
        groups[(s.get('name') or s['dir']).lower()].append(s)

    def copy_score(s):
        parts = Path(s['path']).parts
        hidden = sum(1 for x in parts if x.startswith('.'))
        pref = 0
        if parts[:2] == ('plugin', 'skills') or (parts and parts[0] == 'skills'):
            pref = -10
        elif parts and parts[0] == 'plugin':
            pref = -8
        return (hidden, pref, len(parts), s['path'])

    kept, copies = [], []
    for key, items in groups.items():
        if len(items) == 1:
            kept.append(items[0])
            continue
        descs = {(i.get('description') or '')[:240] for i in items}
        same_dir = len({i['dir'] for i in items}) == 1
        if len(descs) == 1 or same_dir:
            items = sorted(items, key=copy_score)
            kept.append(items[0])
            copies.append({'name': key, 'kept': items[0]['path'], 'dropped': [i['path'] for i in items[1:]]})
        else:
            kept.extend(items)
    if copies:
        disc_copies = copies  # attached after discrepancies is created
    else:
        disc_copies = []
    skills = kept
    res['skill_count'] = len(skills)
    res['skills'] = skills
    res['collapsed_copies'] = copies

    # ---- commands, agents, hooks
    def md_list(dirnames):
        out = []
        for f in sorted(files):
            if f.suffix == '.md' and f.parent.name in dirnames and f.name.upper() != 'README.MD' and f.name != 'SKILL.md':
                fm, _ = frontmatter(read(f))
                out.append({'path': rel(f), 'name': fm.get('name') or f.stem, 'description': fm.get('description'),
                            'other_frontmatter': {k: v for k, v in fm.items() if k not in ('name', 'description')}})
        return out
    res['commands'] = md_list({'commands'})
    res['agents'] = md_list({'agents'})
    hooks = []
    for f in sorted(files):
        if f.name == 'hooks.json' or (f.parent.name == 'hooks' and f.suffix in ('.json', '.sh', '.py', '.js', '.ts', '.mjs')):
            item = {'path': rel(f)}
            if f.suffix == '.json':
                j = load_json(f)
                h = j.get('hooks') if isinstance(j, dict) else None
                if isinstance(h, dict):
                    item['events'] = {ev: [{'matcher': g.get('matcher'),
                                            'commands': [x.get('command') or x.get('prompt') for x in g.get('hooks', [])]}
                                           for g in groups if isinstance(g, dict)] for ev, groups in h.items()}
                elif '_parse_error' in j:
                    item['parse_error'] = j['_parse_error']
            hooks.append(item)
    res['hooks'] = hooks

    # ---- manifest
    man = {}
    for rp in ('.claude-plugin/plugin.json', '.claude-plugin/marketplace.json', '.cursor-plugin/plugin.json',
               '.codex-plugin/plugin.json', 'gemini-extension.json', 'package.json', 'plugin.json', 'marketplace.json'):
        if (root / rp).exists():
            j = load_json(root / rp)
            keep = {k: j.get(k) for k in ('name', 'version', 'description', 'homepage', 'repository', 'license', 'skills', 'bin') if isinstance(j, dict) and k in j}
            if isinstance(j, dict) and isinstance(j.get('plugins'), list):
                keep['plugins'] = [{'name': x.get('name'), 'source': x.get('source'), 'skills': x.get('skills')} for x in j['plugins'] if isinstance(x, dict)]
            if isinstance(j, dict) and '_parse_error' in j:
                keep['parse_error'] = j['_parse_error']
            man[rp] = keep
    res['manifests'] = man

    # ---- README
    readmes = [f for f in files if f.parent == root and f.name.lower().startswith('readme')]
    install_re = re.compile(r'(npx\s+skills|npx\s+[\w@/.-]*skills|/plugin\s|claude\s+plugin|npm\s+(i|install)\b|pnpm\s|yarn\s+add|git\s+clone|cp\s+-r|curl\s|brew\s|pip\s+install|gemini\s+extensions|codex\s|cursor)', re.I)
    hints, readme_text = [], ''
    for r in readmes:
        t = read(r)
        readme_text += '\n' + t
        for n, ln in enumerate(t.split('\n'), 1):
            if install_re.search(ln):
                hints.append({'file': r.name, 'line': n, 'text': ln.strip()[:200]})
    res['readme'] = {'files': [r.name for r in readmes], 'install_hints': hints[:40]}

    # ---- source files, in citation priority: README, docs/, other markdown, examples/, the skill files
    SKIP_SRC = {'license', 'licence', 'copying', 'notice', 'codeowners', 'makefile'}
    SRC_EXT = {'.md', '.mdx', '.txt', '.rst'}
    DOC_DIRS = {'docs', 'doc', 'documentation'}
    EXAMPLE_DIRS = {'examples', 'example', 'samples', 'sample', 'demos', 'demo'}
    seen_src, source_files = set(), []

    def add_src(p, kind):
        if not p.is_file():
            return
        name = p.name.lower()
        if name in ('license.md', 'licence.md', 'copying.md', 'notice.md') or p.stem.lower() in SKIP_SRC:
            return
        if p.suffix.lower() not in SRC_EXT and not (kind == 'readme' and name.startswith('readme')):
            return
        try:
            if p.stat().st_size > 400000:
                return
        except Exception:
            return
        relp = rel(p)
        if relp in seen_src:
            return
        seen_src.add(relp)
        source_files.append({'path': relp, 'kind': kind, 'lines': read(p).count('\n') + 1})

    readmes = sorted(readmes, key=lambda p: (0 if p.name.lower() in ('readme.md', 'readme') else 1, p.name.lower()))
    for r in readmes:
        add_src(r, 'readme')
    for f in files:
        parts = set(Path(rel(f)).parts)
        if parts & DOC_DIRS:
            add_src(f, 'docs')
    for f in files:
        if f.suffix.lower() in {'.md', '.mdx'} and f.name != 'SKILL.md':
            add_src(f, 'markdown')
    for f in files:
        if set(Path(rel(f)).parts) & EXAMPLE_DIRS:
            add_src(f, 'examples')
    for s in skills:
        add_src(root / s['path'], 'skill')
        d = (root / s['path']).parent
        for f in d.rglob('*'):
            if f.is_file() and f.name != 'SKILL.md' and not (set(f.parts) & SKIP):
                add_src(f, 'skill')
    # keep the citation order, but cap so a large monorepo cannot flood the draft
    def take(kind, pred=None):
        return [x for x in source_files if x['kind'] == kind and (pred(x) if pred else True)]
    trimmed = []
    seen_t = set()
    def add_all(items):
        for x in items:
            if x['path'] in seen_t:
                continue
            seen_t.add(x['path'])
            trimmed.append(x)
    add_all(take('readme'))
    def docs_ok(x):
        parts = Path(x['path']).parts
        if 'images' in parts or 'picks' in parts:
            return False
        return len(parts) <= 3
    add_all(take('docs', docs_ok)[:40])
    md = take('markdown')
    md.sort(key=lambda x: (x['path'].count('/'), x['path']))
    add_all(md[:24])
    add_all(take('examples')[:20])
    add_all(take('skill'))
    source_files = trimmed
    res['source_files'] = source_files
    res['mode'] = 'single-skill' if len(skills) == 1 else 'multi-skill'

    # ---- discrepancies
    disc = []
    names = [s['name'] or s['dir'] for s in skills]
    low = readme_text.lower()
    if readmes:
        not_mentioned = [n for n in names if not re.search(r'(?<![\w-])' + re.escape(n.lower()) + r'(?![\w-])', low)]
        if not_mentioned:
            disc.append({'kind': 'skill_not_in_readme', 'items': not_mentioned,
                         'note': 'skill is in the folder but the README does not mention it. Say so on the page.'})
        known = set(n.lower() for n in names) | set(s['dir'].lower() for s in skills)
        linked = set(m.group(1).lower() for m in re.finditer(r'skills/([\w.-]+)', readme_text))
        ghost = sorted(x for x in linked if x not in known)
        if ghost:
            disc.append({'kind': 'readme_links_missing_skill_dir', 'items': ghost})
        for m in re.finditer(r'(\d+)\s+(?:agent\s+)?skills\b', readme_text, re.I):
            if int(m.group(1)) != len(skills):
                disc.append({'kind': 'readme_count_claim', 'claim': int(m.group(0).split()[0]), 'actual': len(skills), 'text': m.group(0)})
    else:
        disc.append({'kind': 'no_readme'})
    for s in skills:
        if s['name'] and s['name'] != s['dir']:
            disc.append({'kind': 'name_differs_from_dir', 'path': s['path'], 'name': s['name'], 'dir': s['dir']})
        if not s['has_frontmatter'] or not s['name']:
            disc.append({'kind': 'skill_missing_name', 'path': s['path']})
        if not s['description']:
            disc.append({'kind': 'skill_missing_description', 'path': s['path']})
    dup = sorted(set(n for n in names if names.count(n) > 1))
    if dup:
        disc.append({'kind': 'duplicate_skill_name', 'items': dup})
    # klaim manifest vs folder
    for rp, j in man.items():
        sk = j.get('skills')
        if isinstance(sk, list) and len(sk) != len(skills):
            disc.append({'kind': 'manifest_skill_count', 'file': rp, 'claim': len(sk), 'actual': len(skills)})
    # berkas tak terduga di root (mis. sisa "Untitled")
    ok_ext = {'.md', '.json', '.txt', '.yml', '.yaml', '.toml', '.png', '.jpg', '.svg', '.gif', '.mp4', '.webp', '.lock', '.mdx', '.sh', '.py', '.js', '.ts'}
    stray = [f.name for f in root.iterdir() if f.is_file() and not f.name.startswith('.') and f.suffix.lower() not in ok_ext
             and f.name.upper() not in ('LICENSE', 'LICENCE', 'COPYING', 'NOTICE', 'MAKEFILE', 'CODEOWNERS')]
    if stray:
        disc.append({'kind': 'stray_root_files', 'items': stray, 'note': 'berkas tanpa ekstensi di root, mungkin sisa (mis. "Untitled")'})
    no_manifest = not any(k.startswith('.claude-plugin') or k.startswith('.cursor-plugin') for k in man)
    if no_manifest:
        disc.append({'kind': 'no_plugin_manifest', 'note': 'no .claude-plugin: install via npx skills or copy the folder'})
    if disc_copies:
        disc.append({'kind': 'skill_copies_collapsed', 'items': disc_copies,
                     'note': 'identical skill copies in tool folders were collapsed to one card'})
    res['discrepancies'] = disc
    res['summary'] = {'skills': len(skills), 'commands': len(res['commands']), 'agents': len(res['agents']),
                      'hooks_files': len(hooks), 'manifests': sorted(man), 'discrepancy_kinds': sorted(set(d['kind'] for d in disc)),
                      'disable_model_invocation_true': [s['name'] or s['dir'] for s in skills if s['disable_model_invocation'] is True],
                      'mode': res['mode'], 'source_files': len(source_files)}
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('target')
    ap.add_argument('--pretty', action='store_true')
    ap.add_argument('--out')
    ap.add_argument('--keep', help='clone destination folder (not deleted)')
    ap.add_argument('--under', help='only count SKILL.md under this relative directory (README and docs/ at the repo root are still sourced)')
    a = ap.parse_args()
    tmp = None
    t = a.target
    if re.match(r'^(https?://|git@|ssh://)', t) or t.endswith('.git'):
        dest = Path(a.keep) if a.keep else Path(tempfile.mkdtemp(prefix='census-'))
        tmp = None if a.keep else dest
        if not (dest / '.git').exists():
            r = subprocess.run(['git', 'clone', '--depth', '1', t, str(dest)], capture_output=True, text=True)
            if r.returncode:
                sys.exit('git clone gagal: ' + r.stderr.strip())
        root = dest
    else:
        root = Path(t)
        if not root.is_dir():
            sys.exit('bukan folder: %s' % t)
    try:
        res = census(root, under=a.under)
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    s = json.dumps(res, ensure_ascii=False, indent=2 if a.pretty or a.out else None)
    if a.out:
        Path(a.out).write_text(s, encoding='utf8')
        print(json.dumps(res['summary'], ensure_ascii=False, indent=2))
    else:
        print(s)


if __name__ == '__main__':
    main()
