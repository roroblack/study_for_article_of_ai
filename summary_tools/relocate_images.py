# -*- coding: utf-8 -*-
"""Relocate bottom-dumped PDF figure/table images to their correct in-body spots.

Each image lives in a block:
  <figure class="pdf-inline-visual" data-pdf-kind="Figure|Table" data-pdf-number="N"> ... </figure>

Many sit in a trailing
  <section class="pdf-inline-visuals-missing"> ... </section>
("본문에서 정확한 삽입 위치를 자동으로 찾지 못한 원문 자료").

For each such figure we find the first in-body textual reference to that
Figure/Table number (그림 N / Figure N / 표 N / Table N) and move the whole
<figure> block to just after the enclosing block element of that reference.
Figures with no body reference stay in a leftover appendix, renamed to a
neutral "원문 그림·표 모음".

Pure string surgery — base64 payloads are moved verbatim, never parsed.
The originals-data <script> and all data-tr elements are untouched.
"""
from __future__ import annotations
import re, glob, os, sys

ROOT = r"c:\_proj\study_for_article_of_ai"

FIG_RE = re.compile(r'<figure class="pdf-inline-visual"[^>]*>.*?</figure>', re.S)
MISS_RE = re.compile(
    r'<section class="pdf-inline-visuals-missing">(.*?)</section>', re.S)


def read(p):
    for enc in ("utf-8-sig", "utf-8", "cp949", "latin1"):
        try:
            return open(p, encoding=enc).read()
        except UnicodeDecodeError:
            continue
    return open(p, encoding="utf-8", errors="ignore").read()


def kind_num(fig_html):
    k = re.search(r'data-pdf-kind="([^"]+)"', fig_html)
    n = re.search(r'data-pdf-number="([^"]+)"', fig_html)
    return (k.group(1) if k else None), (n.group(1) if n else None)


def ref_patterns(kind, num):
    """Body reference regexes for a given Figure/Table number."""
    # Use (?!\d) instead of \b: a trailing Korean particle ("그림 2를") is a word
    # char, so \b after the digit would fail. (?!\d) still blocks 2 matching 20.
    num = re.escape(num)
    if kind == "Figure":
        return [rf'그림\s*{num}(?!\d)', rf'Figure\s*{num}(?!\d)', rf'Fig\.?\s*{num}(?!\d)']
    else:
        return [rf'표\s*{num}(?!\d)', rf'Table\s*{num}(?!\d)', rf'Tab\.?\s*{num}(?!\d)']


def find_anchor_end(body, kind, num):
    """Return insertion index in body (just after enclosing block of first ref)."""
    first = None
    for pat in ref_patterns(kind, num):
        m = re.search(pat, body)
        if m and (first is None or m.start() < first):
            first = m.start()
    if first is None:
        return None
    # find end of enclosing block: next </p>, </li>, </div>, </section> after ref
    m = re.search(r'</p>|</li>|</figure>|</div>|</section>', body[first:])
    if not m:
        return None
    return first + m.end()


def process(path, dry=False):
    t = read(path)
    name = os.path.basename(os.path.dirname(path))
    mm = MISS_RE.search(t)
    if not mm:
        return f"{name}: no missing-section (skip)"
    miss_inner = mm.group(1)
    figs = FIG_RE.findall(miss_inner)
    if not figs:
        return f"{name}: missing-section empty"

    # Anchor search + insertion happen ONLY in the visible translated body,
    # i.e. before the originals-data <script> (English JSON must never be an
    # anchor, and we must never inject a <figure> inside the JSON).
    od = re.search(r'<script[^>]*id=["\']originals-data["\']', t)
    body_limit = od.start() if od else mm.start()
    body = t[:body_limit]          # visible Korean translation only
    middle = t[body_limit:mm.start()]   # originals-data script etc.
    tail = t[mm.end():]

    # numbers already inline in body (avoid duplicates)
    inline_keys = set()
    for fm in FIG_RE.finditer(body):
        k, n = kind_num(fm.group(0))
        inline_keys.add((k, n))

    moved, leftover, dup = [], [], []
    # Build list of (insertion_index, figure_html) then apply from the end
    inserts = []
    leftover_figs = []
    for fig in figs:
        k, n = kind_num(fig)
        key = f"{k}{n}"
        if (k, n) in inline_keys:
            dup.append(key)
            leftover_figs.append(fig)   # keep duplicates in the appendix
            continue
        idx = find_anchor_end(body, k, n)
        if idx is None:
            leftover.append(key)
            leftover_figs.append(fig)
            continue
        inserts.append((idx, fig))
        inline_keys.add((k, n))
        moved.append(key)

    # apply inserts to body from rightmost to leftmost so indices stay valid
    inserts.sort(key=lambda x: x[0], reverse=True)
    new_body = body
    for idx, fig in inserts:
        block = ('\n<figure class="pdf-inline-visual pdf-relocated"'
                 + fig[len('<figure class="pdf-inline-visual"'):] + '\n')
        new_body = new_body[:idx] + block + new_body[idx:]

    if leftover_figs:
        new_miss = ('<section class="pdf-inline-visuals-missing">\n'
                    '<h2>원문 그림·표 모음</h2>\n'
                    '<p>본문에서 직접 참조되지 않아 별도로 모아 둔 원문 자료입니다.</p>\n'
                    + "\n".join(leftover_figs) + "\n</section>")
    else:
        new_miss = ""

    new_t = new_body + middle + new_miss + tail
    summary = (f"{name}: moved={len(moved)} leftover={len(leftover)} dup_skipped={len(dup)}"
               f"  | moved={moved}")
    if not dry:
        open(path, "w", encoding="utf-8").write(new_t)
    return summary


def main():
    args = sys.argv[1:]
    dry = "--dry" in args
    weeks = [a for a in args if a.startswith("w")]
    if not weeks:
        weeks = [f"w{i}" for i in range(2, 23)]
    out = []
    for w in weeks:
        fs = glob.glob(os.path.join(ROOT, w, "01_*.html"))
        if not fs:
            out.append(f"{w}: no 01_ file"); continue
        try:
            out.append(process(fs[0], dry=dry))
        except Exception as e:
            out.append(f"{w}: ERROR {type(e).__name__}: {e}")
    print("\n".join(out))


if __name__ == "__main__":
    main()
