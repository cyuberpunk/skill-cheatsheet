#!/usr/bin/env python3
"""Sensus fakta repo skill agent. Hanya membaca; keluaran JSON ke stdout.

Pemakaian:
  python3 repo_census.py PATH_LOKAL
  python3 repo_census.py https://github.com/owner/repo [--keep DIR]   (clone dangkal ke folder sementara)
  tambahan: --pretty (indent), --out FILE (simpan JSON ke berkas)

Isi: commit HEAD, jumlah dan daftar SKILL.md (name, description, disable-model-invocation, kunci lain,
jumlah baris, apakah punya references/scripts/assets), commands, agents, hooks, manifest
(plugin.json, marketplace.json, package.json, dll), petunjuk pasang dari README, dan selisih README vs folder.
Selisih adalah petunjuk untuk dicek manual, bukan vonis.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

SKIP = {'.git', 'node_modules', '.venv', '__pycache__', 'dist', 'build'}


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


def census(root):
    root = Path(root).resolve()
    rel = lambda p: str(Path(p).relative_to(root))
    res = {'root': str(root), 'name': root.name, 'git': {}}
    res['git'] = {'head': git(root, 'rev-parse', 'HEAD'), 'remote': git(root, 'remote', 'get-url', 'origin'),
                  'date': git(root, 'log', '-1', '--format=%cI')}
    files = list(walk(root))

    # ---- skills
    skills = []
    for p in sorted(f for f in files if f.name == 'SKILL.md'):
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
    res['skill_count'] = len(skills)
    res['skills'] = skills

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

    # ---- discrepancies
    disc = []
    names = [s['name'] or s['dir'] for s in skills]
    low = readme_text.lower()
    if readmes:
        not_mentioned = [n for n in names if not re.search(r'(?<![\w-])' + re.escape(n.lower()) + r'(?![\w-])', low)]
        if not_mentioned:
            disc.append({'kind': 'skill_not_in_readme', 'items': not_mentioned,
                         'note': 'skill ada di folder, README tidak menyebut. Tulis "README tidak menyebut".'})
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
        disc.append({'kind': 'no_plugin_manifest', 'note': 'tidak ada .claude-plugin: pemasangan lewat npx skills atau salin folder'})
    res['discrepancies'] = disc
    res['summary'] = {'skills': len(skills), 'commands': len(res['commands']), 'agents': len(res['agents']),
                      'hooks_files': len(hooks), 'manifests': sorted(man), 'discrepancy_kinds': sorted(set(d['kind'] for d in disc)),
                      'disable_model_invocation_true': [s['name'] or s['dir'] for s in skills if s['disable_model_invocation'] is True]}
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('target')
    ap.add_argument('--pretty', action='store_true')
    ap.add_argument('--out')
    ap.add_argument('--keep', help='folder tujuan clone (tidak dihapus)')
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
        res = census(root)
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
