"""Drop repo examples (ex, opts, edges, OPTS, EDGES) that copy_lint flags or that carry off-palette hex values.
Usage: python3 drop_flagged_examples.py <out>   (edits <out>/src/*/data*.js in place; run before build.py)"""
import re, sys, json, pathlib
sys.path.insert(0, sys.argv[2] if len(sys.argv) > 2 else str(pathlib.Path(__file__).resolve().parent))
from copy_lint import lint_text
def vals(x):
    if isinstance(x, dict): return [w for v in x.values() for w in vals(v)]
    if isinstance(x, list): return [w for v in x for w in vals(v)]
    return [str(x)]
HEX = re.compile(r'#[0-9a-fA-F]{3,8}\b')
ALLOWED = {'#ffe8a3','#bcdcf7','#c3ebd2','#f8cbdc','#dcd1f6','#ffffff','#f3f3f3','#0d0d0d','#0d0e10','#646f79'}
def bad(t):
    return any(lint_text(v) for v in vals(json.loads(t))) or any(h.lower() not in ALLOWED for h in HEX.findall(t))
dec = json.JSONDecoder()
out = pathlib.Path(sys.argv[1]); n = 0
for f in (out / 'src').glob('*/data*.js'):
    s = f.read_text(encoding='utf8'); res = []; pos = 0
    for m in re.finditer(r'(?:\b(?:ex|opts|edges):|var (?:OPTS|EDGES)=)\[', s):
        if m.start() < pos:
            continue
        st = m.end() - 1
        try:
            items, end = dec.raw_decode(s, st)
        except Exception:
            continue
        keep = [x for x in items if not bad(json.dumps(x, ensure_ascii=False))]
        n += len(items) - len(keep)
        res.append(s[pos:st]); res.append(json.dumps(keep, ensure_ascii=False)); pos = end
    res.append(s[pos:])
    f.write_text(''.join(res), encoding='utf8')
print('dropped', n)
