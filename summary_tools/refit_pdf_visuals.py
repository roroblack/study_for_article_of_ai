#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Re-crop PDF figure/table images so the actual visual is not cut off.

The earlier embed tools cropped a FIXED fraction of page height around the
caption (Figure: ~0.46*H above; Table: ~0.38*H below). When the real figure/
table extended past that band, its top/bottom got sliced. This rebuilds each
embedded image by detecting the visual's true bounds on the page:

  1. Find the caption block (e.g. "Figure 3:" / "Table 2:").
  2. Collect the page's drawing/image rects and the text blocks that belong to
     the visual (between the previous caption / column gap and this caption,
     for figures placed above their caption; below it for tables).
  3. Take the union of those rects, clamp to the text column, pad, then render.
  4. Verify the render: if dark content still touches the top/bottom edge,
     expand that side and re-render (up to a few tries).

Only the base64 inside each existing
  <figure class="pdf-inline-visual" data-pdf-kind=.. data-pdf-number=..>
is replaced. data-tr / originals-data / structure are untouched.
"""
from __future__ import annotations

import base64
import glob
import os
import re
import sys
from io import BytesIO

import fitz
from PIL import Image, ImageChops

ROOT = r"c:\_proj\study_for_article_of_ai"

FIG_BLOCK_RE = re.compile(
    r'(<figure class="pdf-inline-visual[^"]*"[^>]*'
    r'data-pdf-kind="(Figure|Table)"[^>]*data-pdf-number="([^"]+)"[^>]*>)'
    r'([\s\S]*?)</figure>',
    re.IGNORECASE,
)
IMG_SRC_RE = re.compile(r'(<img\b[^>]*\bsrc=")data:image/[^;]+;base64,[^"]*(")', re.I)
PAGE_HINT_RE = re.compile(r'\.pdf\s*p\.?\s*(\d+)', re.I)
SRC_HINT_RE = re.compile(r'<span>([^<]*?\.pdf)', re.I)


def read(p):
    for enc in ("utf-8-sig", "utf-8", "cp949", "latin1"):
        try:
            return open(p, encoding=enc).read()
        except UnicodeDecodeError:
            continue
    return open(p, encoding="utf-8", errors="ignore").read()


# ---------------------------------------------------------------- geometry ----
def caption_rect_on_page(page, kind, number):
    """Locate the caption block 'Kind Number:' and return its rect."""
    pat = re.compile(rf"^\s*{kind}\s+{re.escape(number)}\s*[:.]", re.I)
    best = None
    for b in page.get_text("blocks"):
        txt = str(b[4])
        if pat.match(txt):
            r = fitz.Rect(b[:4])
            # prefer the topmost matching block
            if best is None or r.y0 < best.y0:
                best = r
    return best


def column_x_bounds(page, cap_rect):
    """Estimate the text column x-range around the caption (handles 2-column)."""
    pr = page.rect
    if cap_rect is None:
        return pr.x0 + 6, pr.x1 - 6
    # widen slightly beyond the caption; clamp to half-page column if narrow
    cx0, cx1 = cap_rect.x0, cap_rect.x1
    # snap to page or half-page
    mid = (pr.x0 + pr.x1) / 2
    if cx1 < mid - 4:          # left column
        x0, x1 = pr.x0 + 6, mid + 6
    elif cx0 > mid + 4:        # right column
        x0, x1 = mid - 6, pr.x1 - 6
    else:                       # spans full width
        x0, x1 = pr.x0 + 6, pr.x1 - 6
    return min(x0, cx0) - 4, max(x1, cx1) + 4


def _row_ink_profile(page, x0, x1, zoom=1.3):
    """Render the column strip and return (ys, ink[]) row-wise ink fractions."""
    pr = page.rect
    strip = fitz.Rect(max(pr.x0, x0), pr.y0, min(pr.x1, x1), pr.y1)
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=strip, alpha=False)
    img = Image.open(BytesIO(pix.tobytes("png"))).convert("L")
    W, H = img.size
    px = img.load()
    ink = []
    for y in range(H):
        c = 0
        for x in range(0, W, 3):           # sample every 3rd px for speed
            if px[x, y] < 200:
                c += 1
        ink.append(c / max(1, (W // 3 + 1)))
    # map row index -> page-y
    sy = (strip.height) / H
    return strip, sy, ink


def _gap_bounds(ink, sy, strip_top, cap_y_in_strip, direction, min_gap_pts, page_h_pts):
    """Walk from the caption row through ink until a sustained whitespace gap.

    direction: -1 walk up (figures above caption), +1 walk down (tables below).
    Returns the page-y bound where the visual ends.
    """
    n = len(ink)
    cap_row = int(cap_y_in_strip / sy)
    cap_row = max(0, min(n - 1, cap_row))
    gap_rows = max(3, int(min_gap_pts / sy))
    ink_thresh = 0.012                       # row considered "has content"
    # skip the caption's own rows first
    r = cap_row
    # step over any immediate blank right next to caption
    run_blank = 0
    last_content = cap_row
    r += direction
    while 0 <= r < n:
        if ink[r] > ink_thresh:
            last_content = r
            run_blank = 0
        else:
            run_blank += 1
            if run_blank >= gap_rows:
                break
        r += direction
    return strip_top + last_content * sy


def visual_union_rect(page, kind, cap_rect):
    """Detect the figure/table band via column ink-gap analysis (robust to layout)."""
    pr = page.rect
    x0, x1 = column_x_bounds(page, cap_rect)
    if cap_rect is None:
        return fitz.Rect(x0, pr.y0, x1, pr.y1)

    strip, sy, ink = _row_ink_profile(page, x0, x1)
    min_gap = pr.height * 0.022              # ~2.2% page height of whitespace ends the visual
    cap_y0_in = cap_rect.y0 - strip.y0
    cap_y1_in = cap_rect.y1 - strip.y0

    if kind == "Figure":
        # figure sits ABOVE caption: walk up from caption top
        top = _gap_bounds(ink, sy, strip.y0, cap_y0_in, -1, min_gap, pr.height)
        bottom = cap_rect.y1                  # include the caption
        # safety: if detection collapsed (figure right at caption), grab a band
        if cap_rect.y0 - top < pr.height * 0.06:
            top = max(pr.y0, cap_rect.y0 - pr.height * 0.5)
    else:
        # table usually BELOW caption: walk down from caption bottom
        top = cap_rect.y0
        bottom = _gap_bounds(ink, sy, strip.y0, cap_y1_in, +1, min_gap, pr.height)
        if bottom - cap_rect.y1 < pr.height * 0.04:
            # maybe table is ABOVE caption -> walk up instead
            up = _gap_bounds(ink, sy, strip.y0, cap_y0_in, -1, min_gap, pr.height)
            if cap_rect.y0 - up > pr.height * 0.06:
                top, bottom = up, cap_rect.y1

    return fitz.Rect(x0, max(pr.y0, top), x1, min(pr.y1, bottom))


def pad_clamp(page, rect, pad=10):
    pr = page.rect
    return fitz.Rect(
        max(pr.x0, rect.x0 - pad),
        max(pr.y0, rect.y0 - pad),
        min(pr.x1, rect.x1 + pad),
        min(pr.y1, rect.y1 + pad),
    )


# ---------------------------------------------------------------- rendering ----
def render(page, rect, zoom=2.0):
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=rect, alpha=False)
    return Image.open(BytesIO(pix.tobytes("png"))).convert("RGB")


def content_edges(img, thresh=18, tol=2):
    """Which edges dark content touches: returns set of 'T','B','L','R'."""
    g = img.convert("L")
    diff = ImageChops.difference(g, Image.new("L", g.size, 255))
    bbox = diff.point(lambda p: 255 if p > thresh else 0).getbbox()
    if not bbox:
        return set()
    l, t, r, b = bbox
    W, H = img.size
    e = set()
    if l <= tol:
        e.add("L")
    if t <= tol:
        e.add("T")
    if r >= W - tol:
        e.add("R")
    if b >= H - tol:
        e.add("B")
    return e


def fit_rect(page, kind, cap_rect):
    """Detect rect, then expand any side whose content still touches the edge."""
    rect = pad_clamp(page, visual_union_rect(page, kind, cap_rect), pad=10)
    pr = page.rect
    for _ in range(4):
        img = render(page, rect, zoom=1.4)
        e = content_edges(img)
        grow = 0.0
        nr = fitz.Rect(rect)
        step = pr.height * 0.08
        wstep = pr.width * 0.06
        if "T" in e and rect.y0 > pr.y0 + 1:
            nr.y0 = max(pr.y0, rect.y0 - step); grow += 1
        if "B" in e and rect.y1 < pr.y1 - 1:
            nr.y1 = min(pr.y1, rect.y1 + step); grow += 1
        if "L" in e and rect.x0 > pr.x0 + 1:
            nr.x0 = max(pr.x0, rect.x0 - wstep); grow += 1
        if "R" in e and rect.x1 < pr.x1 - 1:
            nr.x1 = min(pr.x1, rect.x1 + wstep); grow += 1
        if grow == 0:
            break
        rect = nr
    return rect


def data_uri(page, rect):
    img = render(page, rect, zoom=2.0)
    img.thumbnail((1280, 1700), Image.Resampling.LANCZOS)
    out = BytesIO()
    img.save(out, format="JPEG", quality=82, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(out.getvalue()).decode("ascii")


# ---------------------------------------------------------------- per-week -----
def pdf_for_source(week_dir, src_hint):
    if src_hint:
        cand = os.path.join(week_dir, src_hint)
        if os.path.exists(cand):
            return cand
    pdfs = [p for p in sorted(glob.glob(os.path.join(week_dir, "*.pdf")))
            if not os.path.basename(p).startswith(("01_", "02_", "03_"))]
    return pdfs[0] if pdfs else None


def process(week, dry=False, audit_only=False):
    week_dir = os.path.join(ROOT, week)
    fs = glob.glob(os.path.join(week_dir, "01_*.html"))
    if not fs:
        return f"{week}: no 01_ html"
    path = fs[0]
    t = read(path)
    docs = {}

    def get_doc(pdf_path):
        if pdf_path not in docs:
            docs[pdf_path] = fitz.open(pdf_path)
        return docs[pdf_path]

    fixed = 0
    cut_before = 0
    cut_after = 0
    total = 0
    out_parts = []
    last = 0
    for m in FIG_BLOCK_RE.finditer(t):
        total += 1
        open_tag, kind, number, inner = m.group(1), m.group(2), m.group(3), m.group(4)
        page_hint = PAGE_HINT_RE.search(inner)
        src_hint = SRC_HINT_RE.search(inner)
        # measure current cut state
        cur_b64 = re.search(r'src="data:image/[^;]+;base64,([A-Za-z0-9+/=]+)"', inner)
        if cur_b64:
            try:
                ci = Image.open(BytesIO(base64.b64decode(cur_b64.group(1))))
                if content_edges(ci) & {"T", "B"}:
                    cut_before += 1
            except Exception:
                pass

        if audit_only:
            continue

        pdf_path = pdf_for_source(week_dir, src_hint.group(1) if src_hint else None)
        new_inner = inner
        if pdf_path and page_hint:
            try:
                doc = get_doc(pdf_path)
                pi = int(page_hint.group(1)) - 1
                if 0 <= pi < len(doc):
                    page = doc[pi]
                    cap = caption_rect_on_page(page, kind, number)
                    rect = fit_rect(page, kind, cap)
                    uri = data_uri(page, rect)
                    # verify post
                    verify = render(page, rect, 1.2)
                    if content_edges(verify) & {"T", "B"}:
                        cut_after += 1
                    new_inner = IMG_SRC_RE.sub(rf'\g<1>{uri}\g<2>', inner, count=1)
                    if new_inner != inner:
                        fixed += 1
            except Exception as e:
                new_inner = inner
        out_parts.append(t[last:m.start()])
        out_parts.append(open_tag + new_inner + "</figure>")
        last = m.end()
    out_parts.append(t[last:])

    for d in docs.values():
        d.close()

    if audit_only:
        return f"{week}: images={total} cut(top/bottom)={cut_before}"
    if not dry:
        open(path, "w", encoding="utf-8").write("".join(out_parts))
    return f"{week}: total={total} refit={fixed} cut_before={cut_before} cut_after_still={cut_after}"


def main():
    a = sys.argv[1:]
    dry = "--dry" in a
    audit = "--audit" in a
    weeks = [x for x in a if x.startswith("w")]
    if not weeks:
        weeks = [f"w{i}" for i in range(2, 23)]
    for w in weeks:
        try:
            print(process(w, dry=dry, audit_only=audit))
        except Exception as e:
            print(f"{w}: ERROR {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
