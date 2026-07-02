#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Enrich a full-translation HTML with the visual materials + summary/term/
formula boxes taken from the matching wN/01 summary file (w3/w4 01 format parity).

Config-driven so it works for any paper.
  python enrich_full_translation.py --config <config.json>

config.json:
  {
    "src": "w6/01_한글번역.html",          # summary file (source of figures/boxes)
    "dst": "w6/한글번역_전체완역.html",      # full-translation file to enrich
    "sections": [["src-h2-keyword","dst-heading-keyword"], ...],
    "chapter_anchors": {"3": "결과 (RESULTS)", ...},   # optional: for "Fig N.M",
                       # search refs only after this dst heading (avoid forward-refs)
    "leftover_anchor": "결과 (RESULTS)"      # optional: where to dump unreferenced figs
  }
"""
import json, re, io, sys


def read(p):
    return io.open(p, encoding="utf-8").read()


def extract_div(s, start):
    depth = 0; i = start; n = len(s)
    while i < n:
        if s.startswith('<div', i): depth += 1; i += 4
        elif s.startswith('</div>', i):
            depth -= 1; i += 6
            if depth == 0:
                return s[start:i]
        else:
            i += 1
    return s[start:]


def main():
    args = sys.argv[1:]
    cfg_path = args[args.index('--config') + 1]
    cfg = json.load(io.open(cfg_path, encoding='utf-8'))
    SECT_KEYS = cfg['sections']
    chapter_anchors = cfg.get('chapter_anchors') or {}
    leftover_anchor = cfg.get('leftover_anchor')
    # restrict which visual kinds get transferred (default both). Use ["Figure"]
    # when the full translation already renders tables as real <table> HTML.
    figure_kinds = cfg.get('figure_kinds')  # e.g. ["Figure"] to skip Table crops

    def section_of(h2text):
        for kw, dstkw in SECT_KEYS:
            if kw in h2text:
                return dstkw
        return None

    src = read(cfg['src'])
    dst = read(cfg['dst'])

    # 1) figures
    fig_by_num = {}
    for m in re.finditer(r'<figure\b[^>]*?pdf-inline-visual[\s\S]*?</figure>', src):
        block = m.group(0)
        cap = re.search(r"핵심 캡션은 &#x27;(Figure|Table)\s+(\d+\.\d+|\d+)", block)
        if not cap:
            cap = re.search(r'(Figure|Table)\s+(\d+\.\d+|\d+)', re.sub('<[^>]+>', '', block))
        if not cap:
            continue
        if figure_kinds and cap.group(1) not in figure_kinds:
            continue
        num = cap.group(1) + ' ' + cap.group(2)
        if num not in fig_by_num or len(block) > len(fig_by_num[num]):
            fig_by_num[num] = block

    # 2) boxes grouped by dst-section keyword
    boxes = {}
    cur = None
    for m in re.finditer(r'<h2[^>]*>(.*?)</h2>|<div class="(easy-box|term-box|formula-box)"', src, re.S):
        if m.group(1) is not None:
            cur = section_of(re.sub('<[^>]+>', '', m.group(1)))
        else:
            blk = extract_div(src, m.start())
            if cur:
                boxes.setdefault(cur, []).append(blk)

    # 3) CSS to copy
    css_rules = []
    for sel in (r'\.term-box[^\n]*', r'\.term-box \.term-header[^\n]*', r'\.term-box \.term-body[^\n]*',
                r'\.term-badge[^\n]*', r'\.formula-box[^\n]*', r'\.formula-box \.formula-title[^\n]*',
                r'\.formula-content[^\n]*', r'\.formula-explain[^\n]*', r'\.formula-explain \.fe-title[^\n]*',
                r'\.formula-explain ul[^\n]*', r'\.formula-explain ul li[^\n]*', r'\.formula-simple[^\n]*',
                r'\.easy-box[^\n]*', r'\.easy-box \.easy-header[^\n]*', r'\.easy-box \.easy-body[^\n]*',
                r'\.figure-desc[^\n]*', r'\.figure-desc strong[^\n]*'):
        mm = re.search(r'\n\s*(' + sel + r'\{[^}]*\})', src)
        if mm:
            css_rules.append(mm.group(1).strip())
    pdfstyle = re.search(r'<!-- pdf-inline-visuals-style -->\s*<style>([\s\S]*?)</style>', src)
    if not pdfstyle:
        # fallback: any <style> block that defines .pdf-inline-visual
        for sm in re.finditer(r'<style[^>]*>([\s\S]*?)</style>', src):
            if '.pdf-inline-visual' in sm.group(1):
                pdfstyle = sm; break
    pdfcss = pdfstyle.group(1) if pdfstyle else ''
    inject_css = ('<style id="enrich-css">\n' + '\n'.join(css_rules) + '\n' + pdfcss +
                  '\n.pdf-inline-visual{cursor:default}\n</style>\n')

    # strip prior injection (idempotent)
    dst = re.sub(r'<style id="enrich-css">[\s\S]*?</style>\s*', '', dst)
    dst = re.sub(r'<figure\b[^>]*?pdf-inline-visual[\s\S]*?</figure>\s*', '', dst)
    dst = dst.replace('<!--EBX-->', '').replace('<!--/EBX-->', '')
    while True:
        bm = re.search(r'<div class="(easy-box|term-box|formula-box)"', dst)
        if not bm:
            break
        blk = extract_div(dst, bm.start())
        dst = dst[:bm.start()] + dst[bm.start() + len(blk):]

    dst = dst.replace('</style>', '</style>\n' + inject_css, 1)

    inserts = []
    # 4a) boxes after matching headings (each dst-keyword once)
    used = set()
    for m in re.finditer(r'<(h2|h3)[^>]*>(.*?)</\1>', dst):
        htext = re.sub('<[^>]+>', '', m.group(2))
        for kw_dst in list(boxes.keys()):
            if kw_dst in used:
                continue
            if kw_dst in htext:
                grp = '\n'.join(boxes[kw_dst])
                inserts.append((m.end(), '\n<!--EBX-->\n' + grp + '\n<!--/EBX-->\n'))
                used.add(kw_dst)

    # 4b) figures by reference
    placed, leftover = [], []
    def numkey(x):
        return (x.split()[0], [int(z) for z in x.split()[1].split('.')])
    for num in sorted(fig_by_num, key=numkey):
        kind, n = num.split()
        ko = '그림' if kind == 'Figure' else '표'
        pat = re.compile(r'(?:%s|%s)\s*%s(?!\d)(?!\.\d)' % (kind, ko, re.escape(n)))
        start = 0
        chap = n.split('.')[0]
        anchor = chapter_anchors.get(chap)
        if anchor:
            hm = re.search(re.escape(anchor), dst)
            if hm:
                start = hm.start()
        mm = pat.search(dst, start) or pat.search(dst)
        if not mm:
            leftover.append(num); continue
        sp = dst.rfind('<p class="tr"', 0, mm.start())
        if sp < 0:
            leftover.append(num); continue
        ep = dst.find('</p>', sp)
        if ep < 0:
            leftover.append(num); continue
        ep += 4
        if re.match(r'\s*<div class="orig-hidden">', dst[ep:ep + 60]):
            ep = dst.find('</div>', ep) + 6
        inserts.append((ep, '\n' + fig_by_num[num] + '\n'))
        placed.append(num)

    # 4c) leftover -> after a fallback heading
    if leftover:
        mm = (re.search(r'<h2[^>]*>[^<]*%s[^<]*</h2>' % re.escape(leftover_anchor), dst) if leftover_anchor else None) \
             or re.search(r'<h2[^>]*>[^<]*</h2>', dst)
        if mm:
            block = '\n'.join(fig_by_num[nm] for nm in leftover)
            inserts.append((mm.end(), '\n' + block + '\n'))

    for pos, html in sorted(inserts, key=lambda x: -x[0]):
        dst = dst[:pos] + html + dst[pos:]

    io.open(cfg['dst'], 'w', encoding='utf-8').write(dst)
    print('figures placed by ref: %d | leftover(appended): %d | box-sections: %d'
          % (len(placed), len(leftover), len(used)))
    if leftover:
        print('leftover figs:', leftover)


if __name__ == '__main__':
    main()
