#!/usr/bin/env python3
"""Scan cheatsheet copy for AI-slop phrases (English and Indonesian).

Usage:
  python3 copy_lint.py --root DIR
  python3 copy_lint.py FILE.html [FILE.html ...]
  python3 copy_lint.py --root DIR --fail

Prints JSON: {file, count, hits:[{phrase, lang, where, snippet}]}.
Exit 1 only with --fail when there is at least one hit.
Quoted repo lines, commands, paths, and URLs are skipped.
Phrase lists follow references/COPY.md (antislop-copywriting and better-writing, paraphrased).
"""
from __future__ import annotations

import argparse, html, json, re, sys
from pathlib import Path

# Multi-word and distinctive single-word tells. Keep these checkable and low-noise.
# Word-boundary patterns; matched case-insensitively.
EN = [
    r"unlock the power",
    r"elevate your",
    r"game-?changer",
    r"next-?level",
    r"cutting-?edge",
    r"the future of",
    r"pivotal moment",
    r"a new era",
    r"testament to",
    r"trusted by thousands",
    r"industry-?leading",
    r"world-?class",
    r"experts say",
    r"industry observers",
    r"at its core",
    r"the real question is",
    r"what really matters",
    r"the heart of the matter",
    r"i hope this helps",
    r"let me know if you have any questions",
    r"would you like me to",
    r"let's be honest",
    r"here's the thing",
    r"let's dive",
    r"here's what you need to know",
    r"in this article we'll",
    r"without further ado",
    r"in today's fast-?paced",
    r"ever-?evolving",
    r"digital landscape",
    r"increasingly connected world",
    r"in an era of",
    r"it's not just",
    r"it is not just",
    r"not only .{0,40} but also",
    r"the result\?",
    r"the kicker:",
    r"the best part\?",
    r"plot twist:",
    r"picture this",
    r"imagine a world where",
    r"you might be wondering",
    r"we've all been there",
    r"sound familiar",
    r"if you're like most people",
    r"whether you're a seasoned",
    r"conventional wisdom",
    r"most (?:people|teams) (?:think|get this wrong)",
    r"serves as a",
    r"stands as a",
    r"a myriad of",
    r"a plethora of",
    r"a wide range of",
    r"conduct an analysis",
    r"provide assistance",
    r"read that again",
    r"let that sink in",
    r"the takeaway is",
    r"here is the bottom line",
    r"but that's not all",
    r"just the beginning",
    r"and it gets better",
    r"that changes everything",
    r"in summary",
    r"in conclusion",
    r"all in all",
    r"at the end of the day",
    r"one-size-fits-all",
    r"the future looks bright",
    r"exciting times lie ahead",
    r"as of my last update",
    r"knowledge cutoff",
    r"in order to",
    r"due to the fact that",
    r"it is important to note",
    r"at this point in time",
    r"click here",
    r"something went wrong",
    r"are you sure",
    r"delve",
    r"empower(?:s|ed|ing|ment)?",
    r"seamless(?:ly)?",
    r"revolutionary",
    r"countless",
    r"utilize(?:s|d|ing)?",
]

ID = [
    r"memberdayakan",
    r"solusi komprehensif",
    r"di era digital",
    r"mari kita",
    r"membuka potensi",
    r"revolusioner",
    r"lanskap digital",
    r"di dunia yang (?:semakin )?(?:cepat|sibuk)",
    r"di era teknologi",
    r"bukan hanya .{0,40} (?:melainkan|tapi juga|tetapi juga)",
    r"bukan cuma .{0,40} (?:melainkan|tapi juga|tetapi juga)",
    r"tidak hanya .{0,40} (?:tetapi juga|tapi juga|melainkan)",
    r"pada intinya",
    r"yang (?:sebenarnya )?penting adalah",
    r"berikut (?:adalah )?yang perlu kamu ketahui",
    r"semoga (?:ini )?membantu",
    r"jika ada pertanyaan",
    r"secara keseluruhan",
    r"pada akhirnya",
    r"tak terhitung",
    r"berbagai macam",
    r"masa depan (?:terlihat )?cerah",
    r"sangat penting untuk (?:dicatat|dicermati|diperhatikan)",
    r"perlu dicatat bahwa",
    r"jujur saja",
    r"bayangkan (?:sebuah dunia|kamu)",
    r"kamu mungkin bertanya-tanya",
    r"kita semua pernah",
    r"terdengar familiar",
    r"baik kamu seorang",
    r"berfungsi sebagai",
    r"dan itu belum semua",
    r"intinya adalah",
    r"tanpa basa-basi",
    r"dalam artikel ini",
    r"para ahli mengatakan",
    r"dipercaya ribuan",
    r"kelas dunia",
    r"mengubah segalanya",
    r"klik di sini",
    r"tingkatkan perjalanan",
]

# Words that are slop as vocabulary, but only as standalone adjectives/verbs.
# "mulus" is the usual Indonesian stand-in for seamless.
ID += [r"terdepan", r"mulus"]


def _compile(patterns, lang):
    out = []
    for p in patterns:
        out.append((re.compile(r"(?<![A-Za-z0-9_])(?:" + p + r")(?![A-Za-z0-9_])", re.I | re.S), p, lang))
    return out


RULES = _compile(EN, "en") + _compile(ID, "id")

SKIP_PREFIX = (
    "http://", "https://", "#", "/", "npx ", "pnpm ", "npm ", "git ",
    "$", "./", "../", "src/", "skills/", "plugin/", "public/", "assets/",
)
SKIP_PATH = re.compile(r"^[\w./-]+\.(md|js|json|html|css|ts|tsx|mjs|cjs)$", re.I)
CODE = re.compile(r"`[^`]+`")
QUOTED_ORIG = re.compile(
    r"(?:Deskripsi asli|Original description)\s*:\s*[\"“][^\"”]+[\"”]",
    re.I,
)
QUOTED = re.compile(r"\"[^\"\n]{3,}\"|“[^”\n]{3,}”")


def skip_string(s: str) -> bool:
    t = s.strip()
    if len(t) < 3:
        return True
    low = t.lower()
    if low.startswith(SKIP_PREFIX):
        return True
    if SKIP_PATH.match(t):
        return True
    if re.fullmatch(r"#[0-9a-fA-F]{3,8}", t):
        return True
    return False


def _unescape_js(raw: str) -> str:
    inner = raw[1:-1]
    if "\\" not in inner:
        return inner
    return inner.replace("\\n", "\n").replace("\\t", "\t").replace('\\"', '"').replace("\\'", "'").replace("\\\\", "\\")


def extract_texts(page: str) -> list[tuple[str, str]]:
    texts: list[tuple[str, str]] = []
    body = re.sub(r"<script\b[^>]*>.*?</script>", " ", page, flags=re.I | re.S)
    body = re.sub(r"<style\b[^>]*>.*?</style>", " ", body, flags=re.I | re.S)
    body = re.sub(r"<[^>]+>", " ", body)
    body = html.unescape(body)
    texts.append(("html", body))
    for sm in re.finditer(r"<script\b[^>]*>(.*?)</script>", page, flags=re.I | re.S):
        chunk = sm.group(1)
        for lit in re.finditer(r"\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'", chunk):
            s = _unescape_js(lit.group(0))
            if skip_string(s):
                continue
            texts.append(("js", s))
    return texts


def _clean(s: str) -> str:
    s = QUOTED_ORIG.sub(" ", s)
    s = QUOTED.sub(" ", s)
    s = CODE.sub(" ", s)
    s = html.unescape(s)
    s = s.replace("\u2014", " ").replace("\u2013", " ")
    s = re.sub(r"\s+", " ", s)
    return s


def lint_text(text: str, where: str = "text") -> list[dict]:
    cleaned = _clean(text)
    hits = []
    seen = set()
    for rx, pat, lang in RULES:
        for m in rx.finditer(cleaned):
            key = (pat, m.start(), where)
            if key in seen:
                continue
            seen.add(key)
            a, b = max(0, m.start() - 40), min(len(cleaned), m.end() + 40)
            hits.append({
                "phrase": m.group(0),
                "pattern": pat,
                "lang": lang,
                "where": where,
                "snippet": cleaned[a:b].strip(),
            })
    return hits


def lint_html(page: str) -> list[dict]:
    hits = []
    for where, text in extract_texts(page):
        hits.extend(lint_text(text, where))
    # de-dupe identical phrase+snippet
    uniq, seen = [], set()
    for h in hits:
        k = (h["phrase"].lower(), h["snippet"], h["where"])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(h)
    return uniq


def lint_file(path: Path) -> dict:
    page = path.read_text(encoding="utf8")
    hits = lint_html(page)
    return {"file": str(path), "count": len(hits), "hits": hits}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="folder holding index.html")
    ap.add_argument("--fail", action="store_true", help="exit 1 when a hit is found")
    ap.add_argument("files", nargs="*", help="html files to scan")
    args = ap.parse_args(argv)
    paths = [Path(p) for p in args.files]
    if args.root:
        paths.append(Path(args.root) / "index.html")
    if not paths:
        sys.exit("pass --root DIR or one or more html files")
    rows = [lint_file(p) for p in paths]
    if len(rows) == 1:
        print(json.dumps(rows[0], ensure_ascii=False, indent=2))
        total = rows[0]["count"]
    else:
        out = {"files": [{"file": r["file"], "count": r["count"], "hits": r["hits"]} for r in rows],
               "total": sum(r["count"] for r in rows)}
        print(json.dumps(out, ensure_ascii=False, indent=2))
        total = out["total"]
    if args.fail and total:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
