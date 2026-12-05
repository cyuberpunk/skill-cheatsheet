#!/usr/bin/env python3
"""Check colors and banned patterns in a cheatsheet. Never modifies files.

Usage:
  python3 hex_check.py FILE [FILE...]        print warnings, exit 0 (add --strict: exit 1 if any)
  python3 hex_check.py FILE --json           JSON output
  python3 hex_check.py --hook                Claude Code PostToolUse hook mode (reads JSON from stdin, never blocks)

Color allow-list: 5 pastels + 5 Asana neutrals. Banned: scrollIntoView, backdrop-filter,
em/en dashes (U+2014, U+2013) in page content, content-visibility on a section, and leftover {{PLACEHOLDER}} (including {{t:key}}).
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
        warns.append('colors outside the allow-list: ' + ', '.join(bad_hex) + ' (also check issue numbers written as #123; write "issue 123")')
    if res['scrollIntoView']:
        warns.append('scrollIntoView appears %d times (set nav.scrollLeft / window.scrollTo)' % res['scrollIntoView'])
    if res['backdrop_filter']:
        warns.append('backdrop-filter appears %d times (banned, even in text)' % res['backdrop_filter'])
    if res['em_dash'] or res['en_dash']:
        warns.append('em/en dashes: %d / %d (remove from page content)' % (res['em_dash'], res['en_dash']))
    if res['content_visibility_on_section']:
        warns.append('content-visibility on a section breaks sticky elements (use it on .card only)')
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
    # leftover placeholders only matter for the built index.html
    if Path(fp).name == 'index.html' and res['placeholders_left']:
        warns.append('%d {{PLACEHOLDER}} still in index.html' % res['placeholders_left'])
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
                print('WARNING %s' % f)
                for w in r['warnings']:
                    print('  - ' + w)
            else:
                print('OK %s: allowed colors only, no banned patterns' % f)
            if r['placeholders_left']:
                print('  note: %d {{PLACEHOLDER}} left' % r['placeholders_left'])
        if r['warnings'] and strict:
            code = 1
    if as_json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    return code


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
