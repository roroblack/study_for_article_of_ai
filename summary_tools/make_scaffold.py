#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate _head.html + _foot.html scaffold for a full-translation file.
Usage: python make_scaffold.py <outdir> "<title>" "<subtitle>" "<badge1|badge2|...>"
Interactive features (overlay/tagline/part-summary/reflink) are added later by add_* tools.
"""
import io, sys

CSS = """<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Malgun Gothic', '맑은 고딕', sans-serif; background: #f7f9fc; color: #1f2937; line-height: 1.95; font-size: 15.5px; }
  .hero { background: linear-gradient(135deg, #134e4a 0%, #0d9488 60%, #14b8a6 100%); color: white; padding: 54px 40px; text-align: center; }
  .hero h1 { font-size: 1.75rem; font-weight: 700; margin-bottom: 8px; }
  .hero .subtitle { font-size: 1.0rem; opacity: 0.9; margin-bottom: 14px; }
  .hero .badge { display: inline-block; background: rgba(255,255,255,0.18); border: 1px solid rgba(255,255,255,0.35); border-radius: 20px; padding: 4px 14px; font-size: 0.8rem; margin: 4px; }
  .hero .howto { max-width: 820px; margin: 16px auto 0; background: rgba(0,0,0,0.15); border-radius: 10px; padding: 12px 18px; font-size: 0.86rem; line-height: 1.7; }
  nav { background: #0d9488; position: sticky; top: 0; z-index: 100; padding: 9px 20px; display: flex; gap: 14px; align-items:center; overflow-x: auto; }
  nav .nav-title { color:#fff; font-weight:700; font-size:.85rem; white-space:nowrap; }
  nav a { color: rgba(255,255,255,0.85); text-decoration: none; font-size: 0.8rem; white-space: nowrap; padding: 3px 8px; border-radius: 4px; }
  nav a:hover { background: rgba(255,255,255,0.16); color: white; }
  .container { max-width: 980px; margin: 0 auto; padding: 34px 20px 130px; }
  .paper-section { background: white; border-radius: 12px; padding: 30px 34px; margin-bottom: 22px; box-shadow: 0 2px 10px rgba(0,0,0,0.06); border-top: 4px solid #0d9488; }
  .paper-section h2 { font-size: 1.4rem; color: #134e4a; margin: 6px 0 16px; padding-bottom:8px; border-bottom:2px solid #ccfbf1; }
  .paper-section h3 { font-size: 1.12rem; color: #0d9488; margin: 22px 0 10px; border-left: 4px solid #0d9488; padding-left: 12px; }
  p { margin-bottom: 6px; }
  ul { margin: 4px 0 12px 4px; padding-left: 22px; } li { margin-bottom: 5px; }
  table { width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 0.86rem; }
  th { background: #0d9488; color: white; padding: 8px 12px; text-align: center; }
  td { padding: 7px 12px; border-bottom: 1px solid #e2e8f0; text-align:center; }
  tr:nth-child(even) td { background: #f8fafc; }
  table tr.grp-div td { border-top: 2px solid #0d9488; }
  pre { background:#f8fafc; border:1px solid #e2e8f0; border-left:3px solid #94a3b8; border-radius:0 8px 8px 0; padding:10px 14px; margin:6px 0 14px; font-size:.82rem; overflow-x:auto; white-space:pre-wrap; line-height:1.6; }
  .ex-block { background:#f8fafc; border:1px solid #e2e8f0; border-left:3px solid #94a3b8; border-radius:0 8px 8px 0; padding:10px 14px; margin:6px 0 14px; font-size:.84rem; color:#334155; line-height:1.7; }
  .tr { cursor: pointer; position: relative; padding: 5px 30px 5px 14px; border-left: 3px solid transparent; border-radius: 0 6px 6px 0; transition: background 0.15s, border-color 0.15s; }
  .tr:hover { background: #f0fdfa; border-left-color: #14b8a6; }
  .tr.active { background: #ecfdf5; border-left-color: #0d9488; }
  .tr::after { content: "📖 원문"; position: absolute; right: 8px; top: 6px; font-size: 0.68rem; color:#0d9488; opacity: 0; transition: opacity 0.15s; }
  .tr:hover::after { opacity: 0.8; }
  .orig-hidden { display: none; background: #fffbeb; border-left: 4px solid #f59e0b; padding: 11px 16px; margin: 4px 0 14px 14px; font-size: 0.86rem; color: #78350f; border-radius: 0 8px 8px 0; line-height: 1.7; }
  .orig-hidden.show { display: block; }
  .orig-hidden::before { content: "📖 원문 (Original)"; font-weight: 700; color: #92400e; display: block; margin-bottom: 4px; font-size: 0.74rem; }
  .toggle-controls { position: fixed; right: 20px; bottom: 20px; display: flex; flex-direction: column; gap: 8px; z-index: 200; }
  .toggle-controls button { background: #0d9488; color: white; border: 0; border-radius: 24px; padding: 10px 16px; font-size: 0.82rem; cursor: pointer; box-shadow: 0 4px 12px rgba(13,148,136,0.35); font-family: inherit; }
  .toggle-controls button:hover { background: #0f766e; }
  footer { text-align: center; padding: 30px; color: #94a3b8; font-size: 0.82rem; border-top: 1px solid #e2e8f0; }
  @media (max-width:768px){ .container{padding:20px 12px 130px;} .paper-section{padding:20px;} }
</style>"""

HEAD_FMT = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} — 전체 완역</title>
<script>
MathJax = {{ tex: {{ inlineMath: [['$','$'],['\\\\(','\\\\)']], displayMath: [['$$','$$'],['\\\\[','\\\\]']] }}, options: {{ skipHtmlTags: ['script','noscript','style','textarea','pre'] }} }};
</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
{css}
</head>
<body>
<div class="hero">
  <h1>📘 {title}</h1>
  <div class="subtitle">{subtitle} · <b>전체 완역본</b></div>
  <div>{badges}</div>
  <div class="howto">💡 이 문서는 논문 전문을 문단 단위로 한국어로 옮긴 <b>완역본</b>입니다. 번역 문단에 <b>마우스를 올리면</b> 영어 원문 + 쉬운 풀이가 뜨고, <b>클릭하면</b> 아래로 펼쳐집니다. 우하단 버튼으로 전체 펼치기/접기와 풀이 오버레이 끄기를 할 수 있습니다.</div>
</div>
<nav>
  <span class="nav-title">📘 {navtitle}</span>
  <a href="#top">맨 위로</a>
</nav>
<a id="top"></a>
<div class="container">
"""

FOOT_FMT = """</div>
<div class="toggle-controls">
  <button id="btn-expand">📖 모든 원문 펼치기</button>
  <button id="btn-collapse">📕 모두 접기</button>
</div>
<footer>{title} 전체 완역본</footer>
<script>
(function(){{
  document.querySelectorAll('p.tr, li.tr').forEach(function(p){{
    p.addEventListener('click', function(){{
      var sel = window.getSelection && window.getSelection();
      if (sel && sel.type === 'Range' && sel.toString().length > 0) return;
      var o = p.nextElementSibling;
      if (o && o.classList.contains('orig-hidden')) {{ var s=o.classList.toggle('show'); p.classList.toggle('active', s); }}
    }});
  }});
  document.getElementById('btn-expand').addEventListener('click', function(){{
    document.querySelectorAll('.orig-hidden').forEach(function(o){{ o.classList.add('show'); }});
    document.querySelectorAll('p.tr, li.tr').forEach(function(p){{ var o=p.nextElementSibling; if(o&&o.classList.contains('orig-hidden')) p.classList.add('active'); }});
  }});
  document.getElementById('btn-collapse').addEventListener('click', function(){{
    document.querySelectorAll('.orig-hidden').forEach(function(o){{ o.classList.remove('show'); }});
    document.querySelectorAll('p.tr, li.tr').forEach(function(p){{ p.classList.remove('active'); }});
  }});
}})();
</script>
</body>
</html>
"""


def main():
    outdir, title, subtitle, badges = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
    badge_html = ''.join('<span class="badge">%s</span>' % b for b in badges.split('|'))
    navtitle = title.split('—')[0].split('(')[0].strip()[:24]
    io.open(outdir + '/_head.html', 'w', encoding='utf-8').write(
        HEAD_FMT.format(title=title, subtitle=subtitle, badges=badge_html, navtitle=navtitle, css=CSS))
    io.open(outdir + '/_foot.html', 'w', encoding='utf-8').write(FOOT_FMT.format(title=title))
    print('scaffold written to', outdir)


if __name__ == '__main__':
    main()
