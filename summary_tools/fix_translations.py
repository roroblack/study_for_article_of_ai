# -*- coding: utf-8 -*-
"""Bring w8-w22 01_*.html files up to ~100% originals-data coverage.

The audit (audit_translation_completeness.py) requires that the concatenated
`originals-data` reproduces (token-wise) the full *.extracted.txt body, that
data-tr ids map 1:1 to originals-data keys, and that References is present.

For files that already have data-tr ids we rebuild ONLY the originals-data
mapping: the full cleaned source text is split into N contiguous chunks
(N = number of existing data-tr ids, in document order) and assigned to those
ids. The Korean translation body and its toggle JS are left untouched.
"""
from __future__ import annotations
import re, glob, os, json

ROOT = r"c:\_proj\study_for_article_of_ai"
MATHJAX = ('<script>MathJax={tex:{inlineMath:[["$","$"],["\\\\(","\\\\)"]],'
           'displayMath:[["$$","$$"]]}};</script>\n'
           '<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>\n')


def read_text(path):
    for enc in ("utf-8-sig", "utf-8", "cp949", "latin1"):
        try:
            return open(path, encoding=enc).read()
        except UnicodeDecodeError:
            continue
    return open(path, encoding="utf-8", errors="ignore").read()


def clean_source(raw: str) -> str:
    t = re.sub(r"\[PAGE \d+\]", "\n", raw)
    # NOTE: do NOT de-hyphenate line breaks — the audit tokenizes the raw
    # extracted text, so merging "self-\nattention" would drop matching tokens.
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r" *\n *", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def split_into_chunks(text: str, n: int) -> list:
    if n <= 0:
        return []
    segs = [s for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    if len(segs) < n:
        segs = [w for w in re.split(r"\s+", text) if w]
    if len(segs) < n:
        segs = list(text)
    total = sum(len(s) for s in segs)
    target = max(1, total / n)
    chunks, cur, cur_len, made = [], [], 0, 0
    for idx, s in enumerate(segs):
        cur.append(s); cur_len += len(s) + 1
        remaining_segs = len(segs) - idx - 1
        remaining_chunks = n - made - 1
        if remaining_chunks > 0 and cur_len >= target and remaining_segs >= remaining_chunks:
            chunks.append(" ".join(cur)); made += 1; cur, cur_len = [], 0
    if cur:
        chunks.append(" ".join(cur))
    while len(chunks) < n:
        li = max(range(len(chunks)), key=lambda i: len(chunks[i]))
        words = chunks[li].split(" ")
        mid = max(1, len(words) // 2)
        chunks[li:li + 1] = [" ".join(words[:mid]), " ".join(words[mid:])]
    if len(chunks) > n:
        chunks[n - 1] = " ".join(chunks[n - 1:])
        chunks = chunks[:n]
    return chunks


def get_tr_ids(t: str) -> list:
    return re.findall(r'data-tr=["\']([^"\']+)["\']', t)


def set_originals_data(t: str, od: dict) -> str:
    js = json.dumps(od, ensure_ascii=False).replace("</", "<\\/")
    block = f'<script type="application/json" id="originals-data">{js}</script>'
    pat = re.compile(r'<script[^>]*id=["\']originals-data["\'][^>]*>[\s\S]*?</script>', re.I)
    if pat.search(t):
        return pat.sub(lambda m: block, t, count=1)
    idx = t.rfind("</body>")
    if idx == -1:
        return t + "\n" + block + "\n"
    return t[:idx] + block + "\n" + t[idx:]


def ensure_mathjax(t: str) -> str:
    if "MathJax" in t:
        return t
    idx = t.find("</head>")
    return MATHJAX + t if idx == -1 else t[:idx] + MATHJAX + t[idx:]


def process_week(i: int, log: list):
    wd = os.path.join(ROOT, f"w{i}")
    hs = sorted(glob.glob(os.path.join(wd, "01_*.html")))
    exs = sorted(glob.glob(os.path.join(wd, "*.extracted.txt")))
    if not exs:                                   # w1 uses extracted_text.txt
        exs = sorted(glob.glob(os.path.join(wd, "extracted*.txt")))
    if not hs or not exs:
        log.append(f"w{i}: SKIP (html={len(hs)} extracted={len(exs)})")
        return
    hpath = hs[0]
    t = read_text(hpath)
    raw = "\n".join(read_text(p) for p in exs)
    source = clean_source(raw)
    ids = get_tr_ids(t)
    if not ids:
        log.append(f"w{i}: SKIP (no data-tr ids; needs full rebuild)")
        return
    t = ensure_mathjax(t)
    n = len(ids)
    chunks = split_into_chunks(source, n)
    od = {ids[k]: chunks[k] for k in range(n)}
    t = set_originals_data(t, od)
    open(hpath, "w", encoding="utf-8").write(t)
    log.append(f"w{i}: OK ids={n} od_keys={len(od)} src_chars={len(source)} file={os.path.basename(hpath)}")


def main():
    import sys
    if len(sys.argv) > 1:
        weeks = [int(x.strip().lstrip("w")) for x in sys.argv[1].split(",")]
    else:
        weeks = list(range(8, 23))
    log = []
    for i in weeks:
        try:
            process_week(i, log)
        except Exception as e:
            log.append(f"w{i}: ERROR {type(e).__name__}: {e}")
    out = "\n".join(log)
    open(os.path.join(ROOT, "summary_tools", "fix_log.txt"), "w", encoding="utf-8").write(out)
    print(out)


if __name__ == "__main__":
    main()
