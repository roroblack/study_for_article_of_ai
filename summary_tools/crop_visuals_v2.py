#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Precise figure/table crop for 2-column academic PDFs (band-segmentation).

The earlier refit (fixed-ratio / edge-expand) grabbed neighbouring body text on
dense, borderless, 2-column pages (e.g. BERT). This re-crops each embedded
visual by:

  1. Locating the "Figure N:" / "Table N:" caption block and its column
     (left / right / full) from the caption's x-range.
  2. Rendering ONLY that column as a row-wise ink profile.
  3. Segmenting the column into content BANDS (runs of inked rows separated by
     sustained blank gaps).
  4. Caption band = the band overlapping the caption y-range.
     - Table  -> caption is ABOVE its body: take caption band + the next band(s)
       DOWNWARD until a big gap.
     - Figure -> caption is BELOW its body: take caption band + the next band(s)
       UPWARD until a big gap.
  5. Clip strictly to the column x-range + the merged band y-range (+small pad),
     render at high zoom. Result contains the visual + its caption, no body text.

Only the base64 inside each <figure class="pdf-inline-visual" ...> is replaced;
data-tr / originals-data / structure untouched.
"""
from __future__ import annotations
import base64, glob, os, re, sys
from io import BytesIO
import fitz
from PIL import Image

ROOT = r"c:\_proj\study_for_article_of_ai"
FIG_RE = re.compile(
    r'(<figure class="pdf-inline-visual[^"]*"[^>]*data-pdf-kind="(Figure|Table)"'
    r'[^>]*data-pdf-number="([^"]+)"[^>]*>)([\s\S]*?)</figure>', re.I)
IMG_SRC_RE = re.compile(r'(<img\b[^>]*\bsrc=")data:image/[^;]+;base64,[^"]*(")', re.I)
PAGE_RE = re.compile(r'\.pdf\s*p\.?\s*(\d+)', re.I)
SRC_RE = re.compile(r'<span>([^<]*?\.pdf)', re.I)


def read(p):
    for enc in ("utf-8-sig", "utf-8", "cp949", "latin1"):
        try:
            return open(p, encoding=enc).read()
        except UnicodeDecodeError:
            continue
    return open(p, encoding="utf-8", errors="ignore").read()


def caption_rect(page, kind, num):
    pat = re.compile(rf"^\s*{kind}\s+{re.escape(num)}\s*[:.]", re.I)
    best = None
    for b in page.get_text("blocks"):
        if pat.match(str(b[4])):
            r = fitz.Rect(b[:4])
            if best is None or r.y0 < best.y0:
                best = r
    return best


def column_x(page, cap):
    pr = page.rect
    mid = (pr.x0 + pr.x1) / 2
    if cap is None:
        return pr.x0 + 4, pr.x1 - 4
    if cap.x1 < mid - 4:
        return pr.x0 + 4, mid - 2          # left column
    if cap.x0 > mid + 4:
        return mid + 2, pr.x1 - 4          # right column
    return pr.x0 + 4, pr.x1 - 4            # full width


def ink_profile(page, x0, x1, zoom=2.0):
    pr = page.rect
    strip = fitz.Rect(x0, pr.y0, x1, pr.y1)
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=strip, alpha=False)
    im = Image.open(BytesIO(pix.tobytes("png"))).convert("L")
    W, H = im.size
    px = im.load()
    sy = strip.height / H
    ink = [sum(1 for x in range(0, W, 2) if px[x, y] < 200) / max(1, W // 2 + 1)
           for y in range(H)]
    return sy, ink


def bands(ink, sy, ink_thr=0.012, gap_pt=10.0):
    """Return list of (y0_pt, y1_pt) content bands separated by >=gap_pt blanks."""
    gap_rows = max(2, int(gap_pt / sy))
    out = []
    i = 0
    n = len(ink)
    while i < n:
        if ink[i] > ink_thr:
            j = i
            blank = 0
            last = i
            while j < n:
                if ink[j] > ink_thr:
                    last = j
                    blank = 0
                else:
                    blank += 1
                    if blank >= gap_rows:
                        break
                j += 1
            out.append((i * sy, last * sy))
            i = j
        else:
            i += 1
    return out


def _column_blocks(page, x0, x1):
    """Text/image blocks whose centre falls in [x0,x1], sorted by y0."""
    mid = (x0 + x1) / 2
    out = []
    for b in page.get_text("blocks"):
        bx0, by0, bx1, by1, txt = b[0], b[1], b[2], b[3], str(b[4])
        cx = (bx0 + bx1) / 2
        if x0 - 20 <= cx <= x1 + 20 and (by1 - by0) > 2:
            out.append((by0, by1, bx0, bx1, txt))
    # embedded images / vector drawings in the column
    try:
        for im in page.get_image_info(xrefs=False):
            r = im["bbox"]
            if x0 - 20 <= (r[0] + r[2]) / 2 <= x1 + 20:
                out.append((r[1], r[3], r[0], r[2], "<img>"))
    except Exception:
        pass
    try:
        for d in page.get_drawings():
            r = d["rect"]
            if (r.x1 - r.x0) > 12 and (r.y1 - r.y0) > 6 and x0 - 20 <= (r.x0 + r.x1) / 2 <= x1 + 20:
                out.append((r.y0, r.y1, r.x0, r.x1, "<draw>"))
    except Exception:
        pass
    out.sort(key=lambda b: b[0])
    return out


_CAP_RE = re.compile(r"^\s*(Table|Figure)\s+\d+\s*[:.]", re.I)


def visual_rect(page, kind, cap):
    """Block-based extent: collect the visual's blocks adjacent to the caption.

    Borderless 2-column tables can't be separated from prose by ink alone, but
    table-body blocks are digit-dense and sit directly next to the caption. We
    walk away from the caption (Table: upward, Figure: toward image/drawing
    side), accumulating blocks while the vertical gap stays small and we don't
    cross another caption. Then clip strictly to the column x-range.
    """
    pr = page.rect
    x0, x1 = column_x(page, cap)
    if cap is None:
        return fitz.Rect(x0, pr.y0, x1, pr.y1)

    blocks = _column_blocks(page, x0, x1)
    big_gap = 26.0          # pt; sustained blank that ends the visual
    top, bot = cap.y0, cap.y1
    ux0, ux1 = cap.x0, cap.x1

    def is_caption(txt):
        return bool(_CAP_RE.match(txt))

    def is_prose(by0, by1, txt):
        """A tall, letter-dominant paragraph (not a table row / axis label)."""
        s = txt.strip()
        if s.startswith(("<img>", "<draw>")):
            return False
        letters = sum(c.isalpha() for c in s)
        digits = sum(c.isdigit() for c in s)
        ratio = digits / max(1, letters + digits)
        words = len(s.split())
        return (by1 - by0) > 38 and ratio < 0.12 and words > 18

    if kind == "Table":
        # body sits ABOVE the caption -> walk upward, stop at prose/caption/big-gap
        above = [b for b in blocks if b[1] <= cap.y0 + 2]
        cursor = cap.y0
        for b in reversed(above):
            by0, by1, bx0, bx1, txt = b
            if is_caption(txt):
                break                      # reached previous caption -> stop
            if is_prose(by0, by1, txt):
                break                      # reached body paragraph -> table ends
            if (cursor - by1) > big_gap:
                break                      # big blank -> table ends
            top = min(top, by0)
            ux0 = min(ux0, bx0); ux1 = max(ux1, bx1)
            cursor = by0
    else:
        # Figure: body is usually an image/drawing; could be above or below.
        # Prefer the side (up/down) that has image/drawing/dense content nearby.
        below = [b for b in blocks if b[0] >= cap.y1 - 2]
        above = [b for b in blocks if b[1] <= cap.y0 + 2]
        def grab(seq, upward):
            nonlocal top, bot, ux0, ux1
            cursor = cap.y0 if upward else cap.y1
            seqit = reversed(seq) if upward else seq
            for b in seqit:
                by0, by1, bx0, bx1, txt = b
                if is_caption(txt) or is_prose(by0, by1, txt):
                    break
                gap = (cursor - by1) if upward else (by0 - cursor)
                if gap > big_gap:
                    break
                top = min(top, by0); bot = max(bot, by1)
                ux0 = min(ux0, bx0); ux1 = max(ux1, bx1)
                cursor = by0 if upward else by1
        # figures in these papers sit above their caption
        grab(above, upward=True)
        # if nothing meaningful grabbed above, try below
        if bot - top < 30:
            grab(below, upward=False)

    pad = 6
    rx0 = max(pr.x0, min(ux0, x0) - 2)
    rx1 = min(pr.x1, max(ux1, x1) + 2)
    # keep within the column to avoid pulling the other column's text
    rx0 = max(rx0, x0 - 2); rx1 = min(rx1, x1 + 2)
    return fitz.Rect(rx0, max(pr.y0, top - pad), rx1, min(pr.y1, bot + pad))


def render_uri(page, rect, zoom=2.2):
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=rect, alpha=False)
    img = Image.open(BytesIO(pix.tobytes("png"))).convert("RGB")
    img.thumbnail((1300, 1800), Image.Resampling.LANCZOS)
    out = BytesIO()
    img.save(out, format="JPEG", quality=85, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(out.getvalue()).decode("ascii")


def pdf_for(week_dir, hint):
    if hint:
        c = os.path.join(week_dir, hint)
        if os.path.exists(c):
            return c
    ps = [p for p in sorted(glob.glob(os.path.join(week_dir, "*.pdf")))
          if not os.path.basename(p).startswith(("01_", "02_", "03_"))]
    return ps[0] if ps else None


def process(week, dump=None):
    wd = os.path.join(ROOT, week)
    fs = glob.glob(os.path.join(wd, "01_*.html"))
    if not fs:
        return f"{week}: no 01_ html"
    path = fs[0]
    t = read(path)
    docs = {}
    out = []
    last = 0
    fixed = 0
    for m in FIG_RE.finditer(t):
        open_tag, kind, num, inner = m.group(1), m.group(2), m.group(3), m.group(4)
        ph = PAGE_RE.search(inner)
        sh = SRC_RE.search(inner)
        new_inner = inner
        pdf = pdf_for(wd, sh.group(1) if sh else None)
        if pdf and ph:
            if pdf not in docs:
                docs[pdf] = fitz.open(pdf)
            doc = docs[pdf]
            pi = int(ph.group(1)) - 1
            if 0 <= pi < len(doc):
                page = doc[pi]
                cap = caption_rect(page, kind, num)
                rect = visual_rect(page, kind, cap)
                uri = render_uri(page, rect)
                new_inner = IMG_SRC_RE.sub(lambda mm: mm.group(1) + uri + mm.group(2), inner, count=1)
                if new_inner != inner:
                    fixed += 1
                if dump:
                    os.makedirs(dump, exist_ok=True)
                    pix = page.get_pixmap(matrix=fitz.Matrix(2.2, 2.2), clip=rect, alpha=False)
                    open(os.path.join(dump, f"{kind}{num}.png"), "wb").write(pix.tobytes("png"))
        out.append(t[last:m.start()])
        out.append(open_tag + new_inner + "</figure>")
        last = m.end()
    out.append(t[last:])
    for d in docs.values():
        d.close()
    if not dump:
        open(path, "w", encoding="utf-8").write("".join(out))
    return f"{week}: refit {fixed} visuals"


def main():
    a = sys.argv[1:]
    dump = None
    if "--dump" in a:
        i = a.index("--dump")
        dump = a[i + 1]
        a = a[:i] + a[i + 2:]
    weeks = [x for x in a if x.startswith("w")] or [f"w{i}" for i in range(1, 23)]
    for w in weeks:
        print(process(w, dump=dump))


if __name__ == "__main__":
    main()
