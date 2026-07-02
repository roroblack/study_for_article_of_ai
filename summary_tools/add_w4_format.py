#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bring a wN translation HTML up to the w3/w4 01 format: hero 한 줄 요약(tagline)
[+ howto] + per-section 📖 이 파트 요약(part-summary) + optional nav rebuild.
Config-driven so it works for any paper. Idempotent via markers.

Usage:
  python add_w4_format.py <file.html> --config <config.json> [--rebuild-nav]

config.json:
  {
    "tagline": "📌 한 줄 요약: ...",
    "howto": "💡 사용법: ..."            (optional; injected into hero if no .howto)
    "sections": [["heading-keyword","sec-id","part-summary text"], ...],
    "nav": [["sec-id","label"], ...]      (used only with --rebuild-nav)
    "nav_title": "📘 ..."                  (optional, for rebuilt nav)
  }
"""
import json, re, io, sys

CSS = """<style id="w4format-css">
.tagline { display:inline-block; background:rgba(255,255,255,.16); border:1px solid rgba(255,255,255,.35); border-radius:10px; padding:10px 16px; margin-top:10px; font-size:.96rem; line-height:1.6; }
.part-summary { background:#ecfeff; border:1px solid #a5f3fc; border-left:5px solid #06b6d4; border-radius:8px; padding:14px 18px; margin:14px 0 20px; font-size:.93rem; color:#155e75; line-height:1.75; }
.part-summary .ps-title { font-weight:700; color:#0e7490; margin-bottom:6px; }
.part-wrap { background:#faf5ff; border:1px solid #e9d5ff; border-left:5px solid #a855f7; border-radius:8px; padding:14px 18px; margin:20px 0; font-size:.93rem; color:#5b21b6; line-height:1.75; }
.part-wrap .pw-title { font-weight:700; color:#7c3aed; margin-bottom:6px; }
</style>
"""


def ps_html(sid, text):
    return ('<!--PS--><div class="part-summary" id="%s"><div class="ps-title">📖 이 파트 요약</div>%s</div><!--/PS-->'
            % (sid, text))


def process(path, cfg, rebuild_nav):
    t = io.open(path, encoding='utf-8').read()
    # strip prior injection
    t = re.sub(r'<style id="w4format-css">[\s\S]*?</style>\s*', '', t)
    t = re.sub(r'<div class="tagline">[\s\S]*?</div>\s*', '', t)
    t = re.sub(r'<!--PS-->[\s\S]*?<!--/PS-->\s*', '', t)

    # 1) CSS
    t = t.replace('</style>', '</style>\n' + CSS, 1)

    # 2) tagline (+ optional howto) into hero
    tagline = '<div class="tagline">%s</div>' % cfg['tagline']
    if '<div class="howto">' in t:
        t = t.replace('<div class="howto">', tagline + '\n  <div class="howto">', 1)
    else:
        inject = tagline
        if cfg.get('howto'):
            inject += '\n  <div class="howto">%s</div>' % cfg['howto']
        hm = re.search(r'(<div class="hero">[\s\S]*?</div>\s*)(</div>)', t)
        if hm:
            t = t[:hm.end(1)] + '  ' + inject + '\n' + t[hm.end(1):]

    # 3) per-section part-summary + id on heading
    used = set()
    sections = cfg['sections']
    def repl_heading(m):
        tag, attrs, inner = m.group(1), m.group(2), m.group(3)
        plain = re.sub('<[^>]+>', '', inner)
        for kw, sid, text in sections:
            if sid in used:
                continue
            if kw in plain:
                used.add(sid)
                newattrs = attrs if 'id=' in attrs else attrs + ' id="%s"' % sid
                return '<%s%s>%s</%s>\n%s' % (tag, newattrs, inner, tag, ps_html(sid, text))
        return m.group(0)
    t = re.sub(r'<(h2|h3)([^>]*)>(.*?)</\1>', repl_heading, t)

    # 4) optional nav rebuild
    if rebuild_nav and cfg.get('nav'):
        nav = '<nav>\n'
        if cfg.get('nav_title'):
            nav += '  <span class="nav-title">%s</span>\n' % cfg['nav_title']
        nav += '\n'.join('  <a href="#%s">%s</a>' % (sid, label) for sid, label in cfg['nav'] if sid in used)
        nav += '\n</nav>'
        t = re.sub(r'<nav>[\s\S]*?</nav>', nav, t, count=1)

    io.open(path, 'w', encoding='utf-8').write(t)
    return '%s: tagline + %d part-summaries%s' % (path.split('\\')[-1], len(used), ' + nav' if rebuild_nav else '')


def main():
    args = sys.argv[1:]
    files, cfg_path, rebuild = [], None, False
    i = 0
    while i < len(args):
        if args[i] == '--config':
            cfg_path = args[i + 1]; i += 2
        elif args[i] == '--rebuild-nav':
            rebuild = True; i += 1
        else:
            files.append(args[i]); i += 1
    cfg = json.load(io.open(cfg_path, encoding='utf-8'))
    for f in files:
        print(process(f, cfg, rebuild))


if __name__ == '__main__':
    main()
