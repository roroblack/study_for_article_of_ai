#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Inject visual-interaction features into a wN/01_*.html (idempotent).

Features:
  (A) 시각자료 앵커 링크 클릭 -> 점프 후 그 자료 위/아래 공간 넓은 쪽에
      "↩ 읽던 곳으로 돌아가기" 버튼. 누르면 링크가 있던 문단으로 복귀 + 강조.
  (B) 링크 호버 -> 문단 오버레이 대신 그 시각자료 미리보기.
  (C) .visual-wrap 이미지 클릭 -> 라이트박스 확대(클릭/ESC 닫기).

Guarded by markers so re-running replaces cleanly. data-tr/originals-data/
explains-data and the main toggle IIFE are NOT modified.
"""
import glob, os, re, sys

ROOT = r"c:\_proj\study_for_article_of_ai"

CSS = """
<style id="visual-features-css">
#vis-preview { position:fixed; top:0; left:0; z-index:1100; display:none; pointer-events:none;
  background:#fff; border:1px solid #0d9488; border-radius:12px; padding:8px;
  box-shadow:0 14px 40px -6px rgba(15,118,110,.5); max-width:min(560px,92vw); }
#vis-preview .vp-cap { font-size:.72rem; font-weight:700; color:#0f766e; margin-bottom:5px; }
#vis-preview img { display:block; max-width:100%; max-height:46vh; height:auto; border-radius:6px; }
.back-to-text { display:block; margin:10px auto; background:#0d9488; color:#fff; border:0;
  border-radius:20px; padding:9px 18px; font-size:.9rem; cursor:pointer; box-shadow:0 3px 10px rgba(13,148,136,.3); }
.back-to-text:hover { background:#0f766e; }
.tr.return-flash, .return-flash { animation: retFlash 1.6s ease; }
@keyframes retFlash { 0%,100%{ background:transparent; } 25%{ background:#fef9c3; } }
.visual-wrap img { cursor: zoom-in; }
#img-lightbox { position:fixed; inset:0; z-index:1200; display:none; background:rgba(15,23,42,.92);
  cursor:zoom-out; align-items:center; justify-content:center; padding:24px; }
#img-lightbox.show { display:flex; }
#img-lightbox img { max-width:96vw; max-height:92vh; border-radius:8px; box-shadow:0 10px 50px rgba(0,0,0,.6); }
#img-lightbox .lb-hint { position:fixed; top:16px; right:20px; color:#cbd5e1; font-size:.85rem; }
</style>
"""

HTML_JS = r"""
<div id="vis-preview"><div class="vp-cap"></div><img alt="시각자료 미리보기"></div>
<div id="img-lightbox"><span class="lb-hint">클릭하면 닫힘</span><img alt="확대 이미지"></div>
<script id="visual-features-js">
(function(){
  var ov=document.getElementById('tr-overlay');
  var vp=document.getElementById('vis-preview'), vpImg=vp.querySelector('img'), vpCap=vp.querySelector('.vp-cap');
  var lb=document.getElementById('img-lightbox'), lbImg=lb.querySelector('img');
  var _backBtn=null, _returnEl=null;
  function clearBack(){ if(_backBtn){ _backBtn.remove(); _backBtn=null; } }
  function addBackButton(target){
    clearBack();
    var btn=document.createElement('button');
    btn.className='back-to-text'; btn.textContent='↩ 읽던 곳으로 돌아가기';
    var r=target.getBoundingClientRect();
    if((innerHeight-r.bottom) >= r.top){ target.parentNode.insertBefore(btn, target.nextSibling); }
    else { target.parentNode.insertBefore(btn, target); }
    _backBtn=btn;
    btn.addEventListener('click', function(){
      if(_returnEl){ _returnEl.scrollIntoView({behavior:'smooth', block:'center'});
        _returnEl.classList.add('return-flash'); setTimeout(function(){ _returnEl.classList.remove('return-flash'); },1600); }
      clearBack();
    });
  }
  document.addEventListener('click', function(e){
    var a=e.target.closest('a.ref-link'); if(!a) return;
    var id=(a.getAttribute('href')||'').replace('#',''); var tgt=document.getElementById(id);
    if(!tgt) return;
    e.preventDefault();
    _returnEl=a.closest('.tr, .part-summary, .part-wrap, p, li') || a;
    if(ov) ov.style.display='none';
    hidePreview();
    tgt.scrollIntoView({behavior:'smooth', block:'center'});
    setTimeout(function(){ addBackButton(tgt); }, 380);
  });
  function showPreview(a){
    var id=(a.getAttribute('href')||'').replace('#',''); var tgt=document.getElementById(id);
    if(!tgt) return; var img=tgt.querySelector('img'); if(!img) return;
    if(ov) ov.style.display='none';
    vpImg.src=img.src;
    var cap=tgt.querySelector('.vw-cap'); vpCap.textContent=cap?cap.textContent.trim():a.textContent;
    vp.style.display='block';
    var r=a.getBoundingClientRect(), vw=innerWidth, vh=innerHeight;
    var pw=vp.offsetWidth, ph=vp.offsetHeight, gap=10, mg=8, left, top;
    left=Math.min(Math.max(mg, r.left), vw-pw-mg);
    top = (vh-r.bottom>=ph+gap) ? r.bottom+gap : Math.max(mg, r.top-ph-gap);
    vp.style.left=left+'px'; vp.style.top=top+'px';
  }
  function hidePreview(){ vp.style.display='none'; }
  document.querySelectorAll('a.ref-link').forEach(function(a){
    a.addEventListener('mouseenter', function(){ showPreview(a); });
    a.addEventListener('mouseleave', hidePreview);
  });
  document.querySelectorAll('.visual-wrap img').forEach(function(img){
    img.addEventListener('click', function(){ lbImg.src=img.src; lb.classList.add('show'); });
  });
  lb.addEventListener('click', function(){ lb.classList.remove('show'); lbImg.src=''; });
  document.addEventListener('keydown', function(e){ if(e.key==='Escape'){ lb.classList.remove('show'); hidePreview(); } });
  // 링크 미리보기 중에는 문단 호버 오버레이 억제
  if(ov){ var _ms=window.MutationObserver; }
})();
</script>
"""


def read(p):
    for enc in ("utf-8-sig", "utf-8", "cp949", "latin1"):
        try:
            return open(p, encoding=enc).read()
        except UnicodeDecodeError:
            continue
    return open(p, encoding="utf-8", errors="ignore").read()


def add_subscripts_and_dividers(t):
    """BERT<sub>BASE/LARGE</sub> + emphasize the row where a BERT group starts."""
    def fix_table(m):
        block = m.group(0)
        rows = re.findall(r'<tr[^>]*>[\s\S]*?</tr>', block)
        prev_bert = None
        new = block
        for r in rows:
            cell = re.search(r'<t[dh][^>]*>([\s\S]*?)</t[dh]>', r)
            first = re.sub(r'<[^>]+>', '', cell.group(1)).strip() if cell else ''
            is_bert = first.upper().startswith("BERT")
            rr = re.sub(r'BERT\s*BASE\b', 'BERT<sub>BASE</sub>', r)
            rr = re.sub(r'BERT\s*LARGE\b', 'BERT<sub>LARGE</sub>', rr)
            if is_bert and prev_bert is False and 'grp-div' not in rr:
                rr = rr.replace('<tr>', '<tr class="grp-div">', 1)
            prev_bert = is_bert
            if rr != r:
                new = new.replace(r, rr, 1)
        return new
    t = re.sub(r'<table class="data-table">[\s\S]*?</table>', fix_table, t)
    if 'tr.grp-div' not in t:
        css = ('\ntable.data-table tr.grp-div td, table.data-table tr.grp-div th { border-top: 2.5px solid #0f766e; }'
               '\ntable.data-table sub { font-size: 0.72em; }\n')
        t = t.replace('</style>', css + '</style>', 1)
    return t


def process(week):
    fs = glob.glob(os.path.join(ROOT, week, "01_*.html"))
    if not fs:
        return f"{week}: no 01_ html"
    path = fs[0]
    t = read(path)
    # remove prior injection (idempotent)
    t = re.sub(r'<style id="visual-features-css">[\s\S]*?</style>\s*', '', t)
    t = re.sub(r'<div id="vis-preview">[\s\S]*?</div>\s*', '', t)
    t = re.sub(r'<div id="img-lightbox">[\s\S]*?</div>\s*', '', t)
    t = re.sub(r'<script id="visual-features-js">[\s\S]*?</script>\s*', '', t)
    # subscripts + dividers
    t = add_subscripts_and_dividers(t)
    # inject css before first </style>, html+js before </body>
    t = t.replace('</style>', CSS + '</style>', 1) if '</style>' in t else CSS + t
    idx = t.rfind('</body>')
    t = (t[:idx] + HTML_JS + '\n' + t[idx:]) if idx != -1 else t + HTML_JS
    open(path, "w", encoding="utf-8").write(t)
    return f"{week}: visual features injected"


def main():
    weeks = [x for x in sys.argv[1:] if x.startswith("w")] or ["w3", "w4"]
    for w in weeks:
        print(process(w))


if __name__ == "__main__":
    main()
