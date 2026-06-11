# -*- coding: utf-8 -*-
"""Place every leftover PDF figure/table into the body, then delete the dump section.

The trailing <section class="pdf-inline-visuals-missing"> ("원문 그림·표 모음")
must disappear: every image is moved to an appropriate in-body location.

Two modes:
  --describe wN
      Emit JSON the placement agent needs: each leftover figure's key/kind/
      number/page/caption, plus the list of body anchor points (section id +
      heading text). base64 payloads are never included.
  --apply wN mapping.json
      mapping.json: {"FigureN" or "TableN": {"anchor": "<section-id>",
                     "where": "after-heading"|"end-of-section"}}
      Move each leftover figure to the chosen anchor, then remove the dump
      section. base64 moved verbatim. data-tr / originals-data untouched.

Idempotent-ish: only operates on figures currently inside the dump section.
"""
from __future__ import annotations
import re, glob, os, sys, json, html

ROOT = r"c:\_proj\study_for_article_of_ai"
MISS_RE = re.compile(
    r'<section class="pdf-inline-visuals-missing">(.*?)</section>', re.S)
FIG_RE = re.compile(r'<figure class="pdf-inline-visual"[^>]*>.*?</figure>', re.S)


def read(p):
    for enc in ("utf-8-sig", "utf-8", "cp949", "latin1"):
        try:
            return open(p, encoding=enc).read()
        except UnicodeDecodeError:
            continue
    return open(p, encoding="utf-8", errors="ignore").read()


def html_path(w):
    fs = glob.glob(os.path.join(ROOT, w, "01_*.html"))
    return fs[0] if fs else None


def fig_key(fig):
    k = re.search(r'data-pdf-kind="([^"]+)"', fig)
    n = re.search(r'data-pdf-number="([^"]+)"', fig)
    base = f"{k.group(1) if k else '?'}{n.group(1) if n else '?'}"
    # When several source PDFs share a figure/table number, prefix the key with
    # a short source token so duplicate kind+number pairs map independently.
    src = re.search(r'<span>([^<]*?)\.pdf', fig)
    if src:
        token = re.sub(r'[^a-z0-9]', '', src.group(1).lower())[:24]
        if token:
            return f"{token}:{base}"
    return base


def fig_meta(fig):
    k = re.search(r'data-pdf-kind="([^"]+)"', fig)
    n = re.search(r'data-pdf-number="([^"]+)"', fig)
    page = re.search(r'\.pdf\s*p\.?\s*(\d+)', fig)
    cap = re.search(r'<details class="pdf-caption"><summary>[^<]*</summary><p>([^<]{0,160})', fig)
    if not cap:
        cap = re.search(r'<figcaption>([^<]{0,80})', fig)
    return {
        "key": fig_key(fig),
        "kind": k.group(1) if k else None,
        "number": n.group(1) if n else None,
        "page": int(page.group(1)) if page else None,
        "caption": (html.unescape(cap.group(1)).strip() if cap else ""),
    }


def body_anchors(body):
    """List (id, heading) for section/div elements that carry an id + nearby heading."""
    anchors = []
    for m in re.finditer(r'<(?:section|div|h[1-4])[^>]*\bid="([^"]+)"[^>]*>', body):
        sid = m.group(1)
        if sid.startswith("pdf-img") or sid.startswith("orig-"):
            continue
        # heading text: this element's own text if it is a heading, else look ahead
        own = re.match(r'<h[1-4][^>]*>([\s\S]*?)</h[1-4]>', body[m.start():m.start()+400])
        if own:
            htext = re.sub(r'<[^>]+>', '', own.group(1)).strip()[:50]
        else:
            head = re.search(r'<h[1-4][^>]*>([\s\S]*?)</h[1-4]>', body[m.end():m.end()+400])
            htext = re.sub(r'<[^>]+>', '', head.group(1)).strip()[:50] if head else ""
        anchors.append({"id": sid, "heading": htext, "pos": m.start()})
    return anchors


def describe(w):
    t = read(html_path(w))
    mm = MISS_RE.search(t)
    body = t[:mm.start()] if mm else t
    leftover = [fig_meta(f) for f in FIG_RE.findall(mm.group(1))] if mm else []
    out = {
        "week": w,
        "has_dump_section": bool(mm),
        "anchors": [{"id": a["id"], "heading": a["heading"]} for a in body_anchors(body)],
        "leftover_images": leftover,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


def insert_index(body, anchor_id, where):
    m = re.search(rf'<(section|div|h[1-4])[^>]*\bid="{re.escape(anchor_id)}"[^>]*>', body)
    if not m:
        return None
    tag = m.group(1)
    if tag.startswith("h"):
        # heading anchor: place right after the heading, or just before the next
        # heading of same/higher level (so "end-of-section" lands at section end).
        after_head = m.end() + (re.match(r'[\s\S]*?</h[1-4]>', body[m.end():]).end()
                                if re.match(r'[\s\S]*?</h[1-4]>', body[m.end():]) else 0)
        if where == "after-heading":
            return after_head
        level = int(tag[1])
        nxt = re.search(rf'<h[1-{level}]\b', body[after_head:])
        return after_head + nxt.start() if nxt else after_head
    if where == "after-heading":
        h = re.search(r'</h[1-4]>', body[m.end():])
        return m.end() + h.end() if h else m.end()
    # end-of-section: walk tag depth from the opening tag to its matching close
    depth = 0
    for mm in re.finditer(rf'<{tag}\b|</{tag}>', body[m.start():]):
        if mm.group(0).startswith("</"):
            depth -= 1
            if depth == 0:
                return m.start() + mm.start()
        else:
            depth += 1
    return m.end()


def apply(w, mapping_path):
    path = html_path(w)
    t = read(path)
    mm = MISS_RE.search(t)
    if not mm:
        return f"{w}: no dump section (nothing to place)"
    mapping = json.load(open(mapping_path, encoding="utf-8"))
    dump_inner = mm.group(1)
    figs = FIG_RE.findall(dump_inner)

    # remove dump section first (figures captured in `figs`)
    body = t[:mm.start()]
    tail = t[mm.end():]

    placed, unplaced = [], []
    inserts = []  # (index_in_body, figure_html)
    for fig in figs:
        key = fig_key(fig)
        spec = mapping.get(key)
        if not spec:
            unplaced.append(key)
            continue
        idx = insert_index(body, spec["anchor"], spec.get("where", "end-of-section"))
        if idx is None:
            unplaced.append(key + "(anchor-miss)")
            continue
        inserts.append((idx, fig, key))

    inserts.sort(key=lambda x: x[0], reverse=True)
    for idx, fig, key in inserts:
        block = ('\n<figure class="pdf-inline-visual pdf-placed"'
                 + fig[len('<figure class="pdf-inline-visual"'):] + '\n')
        body = body[:idx] + block + body[idx:]
        placed.append(key)

    # any unplaced figures: keep a minimal dump section so nothing is lost
    if unplaced:
        leftover_figs = [f for f in figs if fig_key(f) in
                         set(u.split("(")[0] for u in unplaced)]
        keep = ('<section class="pdf-inline-visuals-missing">\n'
                '<h2>원문 그림·표 모음</h2>\n' + "\n".join(leftover_figs) + "\n</section>")
        new_t = body + keep + tail
    else:
        new_t = body + tail

    open(path, "w", encoding="utf-8").write(new_t)
    return f"{w}: placed={len(placed)} unplaced={len(unplaced)} {unplaced if unplaced else ''}"


def add_heading_ids(w):
    """Inject id= onto body headings that lack one, so they can serve as anchors.

    Only rewrites the heading's own start tag (e.g. <h3> -> <h3 id="sec-3">);
    base64 image payloads and every other byte are left untouched. Ids are
    derived from a running counter + heading level so they are stable & unique.
    """
    path = html_path(w)
    t = read(path)
    mm = MISS_RE.search(t)
    body_end = mm.start() if mm else len(t)
    counter = {"n": 0}

    def repl(m):
        tag, attrs, inner = m.group(1), m.group(2), m.group(3)
        if m.start() >= body_end:
            return m.group(0)
        if "id=" in attrs:
            return m.group(0)
        counter["n"] += 1
        return f'<{tag} id="sec-{counter["n"]}"{attrs}>{inner}</{tag}>'

    # process only headings before the dump section
    head = t[:body_end]
    head = re.sub(r'<(h[1-4])((?:\s[^>]*)?)>([\s\S]*?)</\1>', repl, head)
    new_t = head + t[body_end:]
    open(path, "w", encoding="utf-8").write(new_t)
    return f"{w}: injected {counter['n']} heading ids"


def main():
    a = sys.argv[1:]
    if a and a[0] == "--describe":
        describe(a[1])
    elif a and a[0] == "--apply":
        print(apply(a[1], a[2]))
    elif a and a[0] == "--add-ids":
        print(add_heading_ids(a[1]))
    else:
        print("usage: --describe wN | --apply wN mapping.json | --add-ids wN")


if __name__ == "__main__":
    main()
