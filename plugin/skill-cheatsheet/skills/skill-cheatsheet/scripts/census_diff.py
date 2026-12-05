#!/usr/bin/env python3
"""Compare the old census (baseline in the cheatsheet folder) with a new one. Update mode.

Usage:
  python3 census_diff.py OUT/census.json NEW [--json]
  NEW = a census JSON file, a local repo folder (census runs in place), or a git URL (shallow clone).

Reports: skills added, removed, renamed; changed descriptions and flags (disable-model-invocation, other frontmatter, path);
commands, agents, hooks; README install methods; manifests; version and commit.
Exit: 0 no changes, 1 changes, 2 error.
"""
import argparse, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_new(arg):
    p = Path(arg)
    if p.is_file():
        return json.loads(p.read_text(encoding='utf8'))
    sys.path.insert(0, str(HERE))
    import repo_census
    if p.is_dir():
        return repo_census.census(p)
    if arg.startswith(('http://', 'https://', 'git@')):
        import subprocess, tempfile
        tmp = tempfile.mkdtemp(prefix='census-diff-')
        r = subprocess.run(['git', 'clone', '--depth', '1', arg, tmp], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit('clone gagal: ' + r.stderr.strip())
        return repo_census.census(Path(tmp))
    raise SystemExit('NEW bukan berkas, folder, atau URL: %s' % arg)


def key(s):
    return s.get('name') or s.get('dir')


def simple_list(old, new, fields):
    """Bandingkan daftar entri (command/agent) menurut path; kembalikan dict added/removed/changed."""
    o = {e.get('path'): e for e in old or []}
    n = {e.get('path'): e for e in new or []}
    ch = []
    for p in sorted(set(o) & set(n)):
        d = {f: [o[p].get(f), n[p].get(f)] for f in fields if o[p].get(f) != n[p].get(f)}
        if d:
            ch.append({'path': p, 'changes': d})
    return {'added': sorted(set(n) - set(o)), 'removed': sorted(set(o) - set(n)), 'changed': ch}


def hook_sig(h):
    return json.dumps(h, sort_keys=True, ensure_ascii=False)


def compare(old, new):
    r = {}
    os_, ns_ = {key(s): s for s in old['skills']}, {key(s): s for s in new['skills']}
    added, removed = sorted(set(ns_) - set(os_)), sorted(set(os_) - set(ns_))
    renamed = []
    for a in list(added):
        for b in list(removed):
            same_desc = os_[b].get('description') and os_[b].get('description') == ns_[a].get('description')
            same_dir = os_[b].get('dir') == ns_[a].get('dir') and os_[b].get('dir')
            if same_desc or same_dir:
                renamed.append({'from': b, 'to': a, 'dir': [os_[b].get('dir'), ns_[a].get('dir')]})
                added.remove(a)
                removed.remove(b)
                break
    pairs = [(k, os_[k], ns_[k]) for k in sorted(set(os_) & set(ns_))] + [(x['to'], os_[x['from']], ns_[x['to']]) for x in renamed]
    changed = []
    for k, o, n in pairs:
        d = {}
        for f in ('description', 'disable_model_invocation', 'other_frontmatter', 'path'):
            a, b = o.get(f), n.get(f)
            if f == 'disable_model_invocation':
                a, b = bool(a), bool(b)
            if a != b:
                d[f] = [a, b]
        if d:
            changed.append({'skill': k, 'changes': d})
    r['skills'] = {'before': len(os_), 'after': len(ns_), 'added': added, 'removed': removed, 'renamed': renamed, 'changed': changed}
    r['commands'] = simple_list(old.get('commands'), new.get('commands'), ('name', 'description', 'other_frontmatter'))
    r['agents'] = simple_list(old.get('agents'), new.get('agents'), ('name', 'description', 'other_frontmatter'))
    oh, nh = {h.get('path'): hook_sig(h) for h in old.get('hooks') or []}, {h.get('path'): hook_sig(h) for h in new.get('hooks') or []}
    r['hooks'] = {'added': sorted(set(nh) - set(oh)), 'removed': sorted(set(oh) - set(nh)),
                  'changed': [{'path': p, 'changes': {'events': ['(lihat census lama)', '(lihat census baru)']}} for p in sorted(set(oh) & set(nh)) if oh[p] != nh[p]]}
    ot = {h.get('text', '').strip() for h in (old.get('readme') or {}).get('install_hints', [])}
    nt = {h.get('text', '').strip() for h in (new.get('readme') or {}).get('install_hints', [])}
    r['install'] = {'added': sorted(nt - ot), 'removed': sorted(ot - nt)}
    om, nm = old.get('manifests') or {}, new.get('manifests') or {}
    mch = []
    for p in sorted(set(om) | set(nm)):
        if p not in om or p not in nm:
            mch.append({'path': p, 'changes': {'file': ['present' if p in om else 'absent', 'present' if p in nm else 'absent']}})
            continue
        d = {f: [om[p].get(f), nm[p].get(f)] for f in ('name', 'version', 'description', 'license', 'homepage', 'repository') if om[p].get(f) != nm[p].get(f)}
        if d:
            mch.append({'path': p, 'changes': d})
    r['manifests'] = mch
    og, ng = old.get('git') or {}, new.get('git') or {}
    r['git'] = {f: [og.get(f), ng.get(f)] for f in ('head', 'date') if og.get(f) != ng.get(f)}
    return r


def changed_any(r):
    s = r['skills']
    return bool(s['added'] or s['removed'] or s['renamed'] or s['changed'] or r['manifests'] or r['git']
                or r['install']['added'] or r['install']['removed']
                or any(r[k]['added'] or r[k]['removed'] or r[k]['changed'] for k in ('commands', 'agents', 'hooks')))


def short(v, n=140):
    t = json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v
    return t if len(t) <= n else t[:n - 3] + '...'


def around(a, b, w=70):
    """Slices of a and b around the first difference (so a change at the end of long text stays visible)."""
    a, b = a or '', b or ''
    i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
    s = max(0, i - 25)
    f = lambda x: ('...' if s else '') + x[s:s + w] + ('...' if len(x) > s + w else '')
    return f(a), f(b)


def render(r):
    L = []
    s = r['skills']
    L.append('Skills: %d -> %d' % (s['before'], s['after']))
    for k in s['added']:
        L.append('  + added: %s' % k)
    for k in s['removed']:
        L.append('  - removed: %s' % k)
    for x in s['renamed']:
        L.append('  ~ renamed: %s -> %s' % (x['from'], x['to']))
    for c in s['changed']:
        for f, (a, b) in c['changes'].items():
            if isinstance(a, str) and isinstance(b, str):
                a, b = around(a, b)
            else:
                a, b = short(a), short(b)
            L.append('  * %s: %s changed\n      old: %s\n      new: %s' % (c['skill'], f, a, b))
    for name in ('commands', 'agents', 'hooks'):
        d = r[name]
        for p in d['added']:
            L.append('%s + %s' % (name, p))
        for p in d['removed']:
            L.append('%s - %s' % (name, p))
        for c in d['changed']:
            L.append('%s * %s: %s' % (name, c['path'], ', '.join(c['changes'])))
    for t in r['install']['added']:
        L.append('Install + %s' % short(t))
    for t in r['install']['removed']:
        L.append('Install - %s' % short(t))
    for m in r['manifests']:
        for f, (a, b) in m['changes'].items():
            L.append('Manifest %s: %s %s -> %s' % (m['path'], f, short(a, 60), short(b, 60)))
    for f, (a, b) in r['git'].items():
        L.append('Git %s: %s -> %s' % (f, (a or '-')[:12] if f == 'head' else a, (b or '-')[:12] if f == 'head' else b))
    return '\n'.join(L) if len(L) > 1 or changed_any(r) else 'Skills: %d -> %d\nNo changes.' % (s['before'], s['after'])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('old')
    ap.add_argument('new')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    try:
        old = json.loads(Path(a.old).read_text(encoding='utf8'))
        new = load_new(a.new)
        r = compare(old, new)
    except SystemExit:
        raise
    except Exception as e:
        print('galat: %s' % e, file=sys.stderr)
        sys.exit(2)
    r['changed'] = changed_any(r)
    print(json.dumps(r, ensure_ascii=False, indent=1) if a.json else render(r))
    sys.exit(1 if r['changed'] else 0)


if __name__ == '__main__':
    main()
