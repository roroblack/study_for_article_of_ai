# -*- coding: utf-8 -*-
"""Assemble w4/01_한글번역.html (rebuild) addressing the 8 reported issues.

Inputs in w3/_rebuild/ :
  figures.json   - {key: <figure> html block}  (refit-cropped, base64 kept verbatim)
  body.html      - agent-written translation body, NO base64. References visuals
                   by placeholder [[IMG:Figure1]] / [[IMG:Table3]]. Each translated
                   paragraph: <p class="tr" data-tr="N">..</p>
  originals.json - {N: proper-SPACED English original}  (1:1 with data-tr)
  explains.json  - {N: short easy explanation for EVERY paragraph}  (1:1 with
                   data-tr; must be non-empty for all N — 쉬운 풀이 전 문단 필수)
  refs.json      - [{n, text, url}]  40 references with hyperlinks

Outputs w3/01_한글번역.html with:
  #2 proper-spaced originals, correct 1:1 paragraph mapping
  #4 click paragraph -> overlay shows original + easy explanation
  #8 overlay panel placed so it does NOT cover the clicked translation paragraph
  #1 figure/table "원문 이미지 보기" via working <details>
  #3/#5 tables anchored at their home section; "Table N"/"Figure N" become links
  #6 full 40 references with web hyperlinks
  #7 figure/table explanations expandable (details)
"""
from __future__ import annotations
import re, json, os, glob, html as H

ROOT = r"c:\_proj\study_for_article_of_ai"
W3 = os.path.join(ROOT, "w4")
RB = os.path.join(W3, "_rebuild")


def read(p):
    for enc in ("utf-8-sig", "utf-8", "cp949", "latin1"):
        try:
            return open(p, encoding=enc).read()
        except UnicodeDecodeError:
            continue
    return open(p, encoding="utf-8", errors="ignore").read()


HEAD = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>한글 번역 - BERT: Pre-training of Deep Bidirectional Transformers</title>
<script>
MathJax = { tex: { inlineMath: [['$','$'],['\\\\(','\\\\)']], displayMath: [['$$','$$'],['\\\\[','\\\\]']] },
  options: { skipHtmlTags: ['script','noscript','style','textarea','pre'] } };
</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Malgun Gothic','맑은 고딕',sans-serif; background:#f7f9fc; color:#2d3748; line-height:1.9; font-size:15px; }
.hero { background: linear-gradient(135deg,#134e4a 0%,#0d9488 60%,#14b8a6 100%); color:#fff; padding:54px 40px; text-align:center; }
.hero h1 { font-size:2rem; font-weight:700; margin-bottom:8px; }
.hero .subtitle { font-size:1.05rem; opacity:.85; margin-bottom:14px; }
.tagline { display:inline-block; background:rgba(255,255,255,.16); border:1px solid rgba(255,255,255,.35); border-radius:10px; padding:10px 16px; margin-top:10px; font-size:.96rem; }
.badge { display:inline-block; background:rgba(255,255,255,.2); border:1px solid rgba(255,255,255,.35); border-radius:20px; padding:4px 14px; font-size:.82rem; margin:4px; }
.howto { background:#ecfeff; border:1px solid #a5f3fc; border-radius:10px; padding:12px 16px; margin:18px auto 0; max-width:900px; font-size:.9rem; color:#0e7490; }
nav { background:#0d9488; position:sticky; top:0; z-index:100; padding:10px 28px; display:flex; gap:14px; overflow-x:auto; }
nav a { color:rgba(255,255,255,.88); text-decoration:none; font-size:.85rem; white-space:nowrap; padding:4px 8px; border-radius:4px; }
nav a:hover { background:rgba(255,255,255,.15); color:#fff; }
.container { max-width:960px; margin:0 auto; padding:36px 20px 120px; }
.paper-section { background:#fff; border-radius:12px; padding:34px; margin-bottom:26px; box-shadow:0 2px 10px rgba(0,0,0,.07); border-top:5px solid #0d9488; scroll-margin-top:64px; }
.paper-section h2 { font-size:1.5rem; color:#134e4a; margin-bottom:14px; padding-bottom:10px; border-bottom:2px solid #e2e8f0; }
.paper-section h3 { font-size:1.14rem; color:#0f766e; margin:22px 0 10px; }
.tr { cursor: pointer; position: relative; padding: 4px 10px 4px 14px; border-left: 3px solid transparent; border-radius: 0 6px 6px 0; transition: background 0.15s, border-color 0.15s; margin: 11px 0; }
.tr:hover { background: #f0fdfa; border-left-color: #14b8a6; }
.tr::after { content: "🖱 원문·풀이"; position: absolute; right: -2px; top: 50%; transform: translate(100%, -50%); font-size: 0.64rem; font-weight: 700; color: #0d9488; background: #ecfeff; border: 1px solid #a5f3fc; border-radius: 10px; padding: 2px 7px; opacity: 0; transition: opacity 0.15s; pointer-events: none; white-space: nowrap; z-index: 5; }
.tr:hover::after { opacity: 0.65; }
.tr.active::after { opacity: 0; }
.tr.active { background: #ecfdf5; border-left-color: #0d9488; }
.orig-hidden { display: none; background: #fffbeb; border-left: 4px solid #f59e0b; padding: 12px 16px; margin: 8px 0 16px 14px; font-style: italic; font-size: 0.85rem; color: #78350f; border-radius: 0 8px 8px 0; line-height: 1.65; white-space: pre-wrap; }
.orig-hidden.show { display:block; }
.part-summary { background:#ecfeff; border:1px solid #a5f3fc; border-left:5px solid #06b6d4; border-radius:8px; padding:14px 18px; margin:14px 0 20px; }
.part-summary .ps-title { font-weight:700; color:#0e7490; margin-bottom:6px; }
.part-wrap { background:#faf5ff; border:1px solid #e9d5ff; border-left:5px solid #a855f7; border-radius:8px; padding:14px 18px; margin:20px 0; }
.part-wrap .pw-title { font-weight:700; color:#7c3aed; margin-bottom:6px; }
.term-box { background:#f0fdfa; border:1px solid #a7f3d0; border-radius:8px; padding:12px 14px; margin:12px 0; }
.term-box .tb-title { font-weight:700; color:#0d9488; margin-bottom:4px; }
.easy-box { background:#fffbeb; border:1px solid #fde68a; border-radius:8px; padding:14px; margin:12px 0; }
.easy-box .eb-title { font-weight:700; color:#b45309; margin-bottom:4px; }
.formula-box { background:#f8faff; border:2px solid #bfdbfe; border-radius:10px; padding:18px 20px; margin:16px 0; }
.formula-box .fb-title,.formula-box .formula-title { font-weight:700; color:#1d4ed8; margin-bottom:8px; }
.formula-box .fb-explain { margin-top:10px; font-size:.95rem; color:#334155; }
.formula-box .fb-simple { margin-top:8px; background:#eff6ff; border-radius:6px; padding:8px 12px; color:#1e3a8a; }
table.data-table { border-collapse:collapse; width:100%; margin:12px 0; font-size:.9rem; }
table.data-table th, table.data-table td { border:1px solid #cbd5e1; padding:6px 9px; text-align:center; }
table.data-table th { background:#0f766e; color:#fff; }
table.data-table tr:nth-child(even) td { background:#f0fdfa; }
.visual-wrap { margin:18px 0; padding:14px; border:1px solid #cbd5e1; border-radius:10px; background:#fff; scroll-margin-top:64px; }
.visual-wrap .vw-cap { font-weight:700; color:#0f172a; margin-bottom:8px; }
.visual-wrap .vw-cap span { font-size:.8rem; font-weight:400; color:#64748b; margin-left:8px; }
figure.pdf-inline-visual { margin:0; padding:0; border:0; }
figure.pdf-inline-visual figcaption { display:none; }
figure.pdf-inline-visual img { display:block; width:100%; height:auto; border:1px solid #e2e8f0; border-radius:6px; background:#f8fafc; }
.visual-wrap details { margin-top:8px; }
.visual-wrap details > summary { cursor:pointer; color:#0d9488; font-size:.9rem; padding:4px 0; }
.visual-wrap .vw-easy { font-size:.93rem; color:#334155; background:#fffbeb; border-radius:6px; padding:10px 12px; margin-top:8px; }
.visual-wrap .vw-more { font-size:.92rem; color:#475569; background:#f8fafc; border-left:3px solid #cbd5e1; padding:8px 12px; margin-top:6px; }
a.ref-link { color:#0d9488; text-decoration:none; border-bottom:1px dashed #5eead4; font-weight:600; }
a.ref-link:hover { background:#ccfbf1; }
.refs-list { list-style:none; padding:0; }
.refs-list li { padding:7px 0; border-bottom:1px solid #eef2f7; font-size:.9rem; }
.refs-list li .rn { display:inline-block; min-width:30px; color:#0f766e; font-weight:700; }
.refs-list li a { color:#1d4ed8; text-decoration:none; }
.refs-list li a:hover { text-decoration:underline; }
/* ===== 호버 오버레이 (재디자인 v2) ===== */
#tr-overlay { position:fixed; top:0; left:0; max-width:94vw; max-height:60vh; overflow-y:auto; overflow-x:hidden; background:rgba(255,255,255,.98); backdrop-filter:blur(6px); border:0; border-radius:14px; box-shadow:0 18px 50px -8px rgba(15,118,110,.45), 0 4px 14px rgba(0,0,0,.12); z-index:1000; display:none; pointer-events:none; font-size:14px; scrollbar-width:thin; scrollbar-color:#0d9488 #e2e8f0; animation:ovIn .16s cubic-bezier(.2,.8,.3,1); }
#tr-overlay::-webkit-scrollbar { width:11px; }
#tr-overlay::-webkit-scrollbar-track { background:#eef2f7; border-radius:0 14px 14px 0; }
#tr-overlay::-webkit-scrollbar-thumb { background:#0d9488; border-radius:8px; border:2px solid #eef2f7; }
@keyframes ovIn { from { opacity:0; transform:translateY(6px) scale(.985); } to { opacity:1; transform:none; } }
#tr-overlay .ov-bar { height:5px; background:linear-gradient(90deg,#0d9488,#14b8a6,#f59e0b); }
#tr-overlay .ov-body { padding:12px 16px 14px; }
#tr-overlay .ov-sec { margin-top:10px; }
#tr-overlay .ov-label { display:flex; align-items:center; gap:6px; font-size:.7rem; font-weight:800; text-transform:uppercase; letter-spacing:.05em; margin-bottom:5px; }
#tr-overlay .ov-orig .ov-label { color:#b45309; }
#tr-overlay .ov-easy .ov-label { color:#7c3aed; }
#tr-overlay .ov-orig p { background:#fffbeb; border-left:4px solid #f59e0b; border-radius:0 10px 10px 0; padding:11px 13px; font-style:italic; color:#78350f; line-height:1.7; white-space:pre-wrap; word-break:break-word; margin:0; }
#tr-overlay .ov-easy p { background:#f5f3ff; border-left:4px solid #a855f7; border-radius:0 10px 10px 0; padding:11px 13px; color:#4c1d95; line-height:1.72; margin:0; }
.toggle-controls { position: fixed; right: 20px; bottom: 20px; display: flex; flex-direction: column; gap: 8px; z-index: 200; }
.toggle-controls button:hover { background: #0f766e; }
.toggle-controls button { background: #0d9488; color: white; border: 0; border-radius: 24px; padding: 10px 16px; font-size: 0.82rem; cursor: pointer; box-shadow: 0 4px 12px rgba(13,148,136,0.35); font-family: inherit; }
@media (max-width:768px){ .container{padding:20px 12px 120px;} .paper-section{padding:20px;} #tr-overlay{right:4px; left:4px; width:auto;} }
</style>
</head>
<body>
"""

OVERLAY_JS = """
<div id="tr-overlay" aria-hidden="true">
  <div class="ov-bar"></div>
    <div class="ov-body">
    <div class="ov-sec ov-orig"><div class="ov-label">📄 영어 원문</div><p id="ov-orig-text"></p></div>
    <div class="ov-sec ov-easy" id="ov-easy-sec"><div class="ov-label">💡 쉬운 풀이</div><p id="ov-easy-text"></p></div>
  </div>
</div>
<div class="toggle-controls">
  <button id="btn-expand-all">📖 모든 원문 펼치기</button>
  <button id="btn-collapse-all">📕 모두 접기</button>
</div>
<script>
(function(){
  var data = JSON.parse(document.getElementById('originals-data').textContent);
  var exEl = document.getElementById('explains-data');
  var ex = exEl ? JSON.parse(exEl.textContent) : {};
  var items = document.querySelectorAll('.tr[data-tr]');
  var ov = document.getElementById('tr-overlay');
  var ovOrig = document.getElementById('ov-orig-text');
  var ovEasy = document.getElementById('ov-easy-text');
  var ovEasySec = document.getElementById('ov-easy-sec');

  // CLICK: expand the English original right below the paragraph (w4 방식)
  function ensureOrigBox(el){
    var nx = el.nextElementSibling;
    if (nx && nx.classList && nx.classList.contains('orig-hidden') && nx.dataset.for === el.dataset.tr) return nx;
    var box = document.createElement('div');
    box.className = 'orig-hidden'; box.dataset.for = el.dataset.tr;
    box.textContent = data[el.dataset.tr] || '(원문 데이터 누락: id=' + el.dataset.tr + ')';
    el.parentNode.insertBefore(box, el.nextSibling);
    return box;
  }
  items.forEach(function(el){
    el.addEventListener('click', function(){
      var sel = window.getSelection && window.getSelection().toString();
      if (sel && sel.length > 0) return;
      var box = ensureOrigBox(el);
      var showing = box.classList.toggle('show');
      el.classList.toggle('active', showing);
      if(showing) ov.style.display='none';
    });
  });
  var be=document.getElementById('btn-expand-all'), bc=document.getElementById('btn-collapse-all');
  if(be) be.addEventListener('click', function(){ items.forEach(function(el){ ensureOrigBox(el).classList.add('show'); el.classList.add('active'); }); });
  if(bc) bc.addEventListener('click', function(){
    document.querySelectorAll('.orig-hidden.show').forEach(function(b){ b.classList.remove('show'); });
    document.querySelectorAll('.tr.active').forEach(function(el){ el.classList.remove('active'); });
  });

  // HOVER: floating overlay shows original + easy explanation beside the paragraph (never covers it)
  function place(el){
    var r=el.getBoundingClientRect(), vh=innerHeight, gap=8, m=8, left, top;
    left=Math.max(m, r.left);
    var spaceBelow=vh-r.bottom-gap-m, spaceAbove=r.top-gap-m;
    ov.style.maxHeight='';
    var oh=ov.offsetHeight;
    var below=(oh<=spaceBelow)||(spaceBelow>=spaceAbove);
    if(below){ top=r.bottom+gap; if(oh>spaceBelow) ov.style.maxHeight=Math.max(120,spaceBelow)+'px'; }
    else { if(oh>spaceAbove) ov.style.maxHeight=Math.max(120,spaceAbove)+'px'; oh=ov.offsetHeight; top=r.top-oh-gap; }
    top=Math.min(Math.max(m, top), vh-ov.offsetHeight-m);
    ov.style.left=left+'px'; ov.style.top=top+'px';
  }
  function showOverlay(el){
    if(el.classList.contains('active')) return;
    ovOrig.textContent = data[el.dataset.tr] || '(원문 없음)';
    var ez = ex[el.dataset.tr] || '';
    if(ez){ ovEasy.textContent=ez; ovEasySec.style.display=''; } else { ovEasySec.style.display='none'; }
    var r=el.getBoundingClientRect();
    ov.style.width=Math.round(r.width)+'px';
    ov.style.display='block'; place(el);
  }
  function hideOverlay(){ ov.style.display='none'; }
  items.forEach(function(el){
    el.addEventListener('mouseenter', function(){ showOverlay(el); });
    el.addEventListener('mousemove', function(){ if(ov.style.display==='block') place(el); });
    el.addEventListener('mouseleave', hideOverlay);
  });
})();
</script>
"""


def parse_references(pdf_path, max_n=40):
    """Parse [1]..[max_n] references from the PDF's References section.

    IMPORTANT: the last reference ([40]) is immediately followed by the
    "Attention Visualizations" appendix (Figure 3/4/5 captions + repeated
    sentences). Cut at that boundary so [40] does not swallow the appendix
    (which made it ~2700 chars). Each entry gets a Google Scholar search link.
    """
    import fitz, urllib.parse
    doc = fitz.open(pdf_path)
    full = "\n".join(doc[p].get_text("text") for p in range(len(doc)))
    doc.close()
    reftext = full[full.rfind("References"):]
    cut = reftext.find("Attention Visualizations")
    if cut > 0:
        reftext = reftext[:cut]
    out = []
    for chunk in re.split(r'\n(?=\[\d+\]\s)', reftext):
        m = re.match(r'\[(\d+)\]\s([\s\S]+)', chunk.strip())
        if not m or int(m.group(1)) > max_n:
            continue
        txt = re.sub(r'\s+', ' ', m.group(2)).strip()
        txt = re.sub(r'\s+\d{1,3}$', '', txt)          # strip trailing page-number artifact
        words = re.sub(r'[^A-Za-z0-9 .\-]', ' ', txt).split()[:16]
        url = "https://scholar.google.com/scholar?q=" + urllib.parse.quote(" ".join(words))
        out.append({"n": int(m.group(1)), "text": txt, "url": url})
    return out


def link_visual_mentions(html_text):
    """Turn 'Table 1'/'표 1'/'Figure 2'/'그림 2' in prose into anchor links.
    Only operates on text nodes inside <p class="tr">..</p> and part boxes; skips
    headings, captions, the data-table cells, and existing links."""
    def repl_in(segment):
        # Avoid touching text already inside an <a ...>..</a>; we only block when the
        # char right before is an ASCII letter/digit/quote/'>' (not Korean syllables).
        segment = re.sub(r'(?<![A-Za-z0-9">])(Table)\s*([1-4])(?![0-9])',
                         r'<a class="ref-link" href="#tbl-\2">\1 \2</a>', segment)
        segment = re.sub(r'(?<![A-Za-z0-9">])표\s*([1-4])(?![0-9])',
                         r'<a class="ref-link" href="#tbl-\1">표 \1</a>', segment)
        segment = re.sub(r'(?<![A-Za-z0-9">])(Figure)\s*([1-5])(?![0-9])',
                         r'<a class="ref-link" href="#fig-\2">\1 \2</a>', segment)
        segment = re.sub(r'(?<![A-Za-z0-9">])그림\s*([1-5])(?![0-9])',
                         r'<a class="ref-link" href="#fig-\1">그림 \1</a>', segment)
        return segment
    # apply only inside <p class="tr" ..> ... </p>
    def para(m):
        return m.group(1) + repl_in(m.group(2)) + m.group(3)
    return re.sub(r'(<p class="tr"[^>]*>)([\s\S]*?)(</p>)', para, html_text)


def main():
    figs = json.load(open(os.path.join(RB, "figures.json"), encoding="utf-8"))
    body = read(os.path.join(RB, "body.html"))
    originals_raw = read(os.path.join(RB, "originals.json")).strip()
    explains_raw = read(os.path.join(RB, "explains.json")).strip() if os.path.exists(os.path.join(RB, "explains.json")) else "{}"
    refs_path = os.path.join(RB, "refs.json")
    if os.path.exists(refs_path):
        refs = json.load(open(refs_path, encoding="utf-8"))
    else:  # parse straight from the PDF (auto cuts the appendix off [40])
        pdfs = [p for p in glob.glob(os.path.join(W3, "*.pdf"))
                if not os.path.basename(p).startswith(("01_", "02_", "03_"))]
        refs = parse_references(pdfs[0]) if pdfs else []

    # substitute image placeholders -> visual-wrap with anchor id, expandable detail
    missing = []
    def sub(m):
        key = m.group(1).strip()
        if key not in figs:
            missing.append(key); return f"<!-- MISSING {key} -->"
        block = figs[key]
        kind = "fig" if key.lower().startswith("figure") else "tbl"
        num = re.sub(r'\D', '', key)
        anchor = f"{kind}-{num}"
        # pull caption text out of the saved block
        cap = re.search(r'<details class="pdf-caption">[\s\S]*?<p>([\s\S]*?)</p>', block)
        cap_txt = re.sub(r'\s+', ' ', cap.group(1)).strip() if cap else key
        # keep only the <img> figure; preserve the hidden figcaption source span
        # (pdf filename + page) so refit_pdf_visuals.py can re-crop from the page.
        img = re.search(r'<img\b[^>]*>', block)
        img_tag = img.group(0) if img else ""
        src_span = re.search(r'<figcaption>[\s\S]*?(<span>[\s\S]*?</span>)', block)
        cap_line = f'<figcaption>{src_span.group(1)}</figcaption>' if src_span else ''
        title = f'{"그림" if kind=="fig" else "표"} {num}'
        return (f'<div class="visual-wrap" id="{anchor}">'
                f'<div class="vw-cap">📊 {title} <span>원문 PDF</span></div>'
                f'<figure class="pdf-inline-visual" data-pdf-kind="{"Figure" if kind=="fig" else "Table"}" data-pdf-number="{num}">{cap_line}{img_tag}</figure>'
                f'<details open><summary>원문 캡션 보기</summary>'
                f'<div class="vw-more">{H.escape(cap_txt)}</div></details>'
                f'</div>')
    body = re.sub(r'\[\[IMG:([^\]]+)\]\]', sub, body)

    # anchor links for Table/Figure mentions
    body = link_visual_mentions(body)

    # references section (appended into the references paper-section if present, else added)
    ref_items = "\n".join(
        f'<li><span class="rn">[{r["n"]}]</span> {H.escape(r["text"])} '
        f'&nbsp;<a href="{H.escape(r["url"])}" target="_blank" rel="noopener">🔗 검색</a></li>'
        for r in refs)
    ref_html = f'<ul class="refs-list">\n{ref_items}\n</ul>'
    if "[[REFS]]" in body:
        body = body.replace("[[REFS]]", ref_html)
    else:
        body += f'\n<div class="container"><section class="paper-section" id="references"><h2>참고문헌 (References)</h2>{ref_html}</section></div>'

    od_script = '<script type="application/json" id="originals-data">' + originals_raw + '</script>'
    ex_script = '<script type="application/json" id="explains-data">' + explains_raw + '</script>'

    out = HEAD + body + "\n" + od_script + "\n" + ex_script + "\n" + OVERLAY_JS + "\n</body>\n</html>\n"
    open(os.path.join(W3, "01_한글번역.html"), "w", encoding="utf-8").write(out)

    ntr = len(re.findall(r'data-tr=', body))
    nod = len(json.loads(originals_raw))
    nex = len(json.loads(explains_raw))
    nimg = out.count("data:image")
    print(f"assembled: data-tr={ntr} originals={nod} explains={nex} images={nimg} "
          f"refs={len(refs)} missing={missing} table_anchors={len(re.findall(r'id=.tbl-', out))} "
          f"fig_anchors={len(re.findall(r'id=.fig-', out))} reflinks={len(re.findall(r'class=.ref-link', out))}")


if __name__ == "__main__":
    main()
