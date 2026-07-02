#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Inject w4-style interactive features into a wN html (idempotent).

Adds:
  - Hover overlay (#tr-overlay): on hover over a .tr paragraph, a floating
    panel shows the English original + (if available) a 쉬운 풀이.
  - Image lightbox (#img-lightbox): click any figure/visual image to zoom.

Works with both data models:
  - originals-data JSON + data-tr keys (w5/01_한글번역.html)  -> reads data[key]
  - inline <div class="orig-hidden"> right after each .tr (완역)  -> reads sibling

Guarded by marker ids so re-running replaces cleanly. The existing click-to-
expand toggle and expand/collapse buttons are NOT modified.

Usage:
  python add_overlay_features.py <file.html> [--explains explains.json]
"""
import json, re, sys, io

CSS = """<style id="overlay-features-css">
#tr-overlay { position:fixed; top:0; left:0; max-width:94vw; max-height:60vh; overflow-y:auto; overflow-x:hidden;
  background:rgba(255,255,255,.98); backdrop-filter:blur(6px); border:0; border-radius:14px;
  box-shadow:0 18px 50px -8px rgba(15,118,110,.45), 0 4px 14px rgba(0,0,0,.12); z-index:1000; display:none;
  pointer-events:auto; font-size:14px; scrollbar-width:thin; scrollbar-color:#0d9488 #e2e8f0; }
#tr-overlay::-webkit-scrollbar { width:11px; }
#tr-overlay::-webkit-scrollbar-track { background:#eef2f7; border-radius:0 14px 14px 0; }
#tr-overlay::-webkit-scrollbar-thumb { background:#0d9488; border-radius:8px; border:2px solid #eef2f7; }
#tr-overlay .ov-bar { height:5px; background:linear-gradient(90deg,#0d9488,#14b8a6,#f59e0b); }
#tr-overlay .ov-body { padding:12px 16px 14px; }
#tr-overlay .ov-sec { margin-top:10px; }
#tr-overlay .ov-sec:first-child { margin-top:0; }
#tr-overlay .ov-label { display:flex; align-items:center; gap:6px; font-size:.7rem; font-weight:800;
  text-transform:uppercase; letter-spacing:.05em; margin-bottom:5px; }
#tr-overlay .ov-orig .ov-label { color:#b45309; }
#tr-overlay .ov-easy .ov-label { color:#7c3aed; }
#tr-overlay .ov-orig p { background:#fffbeb; border-left:4px solid #f59e0b; border-radius:0 10px 10px 0;
  padding:11px 13px; font-style:italic; color:#78350f; line-height:1.7; white-space:pre-wrap; word-break:break-word; margin:0; }
#tr-overlay .ov-easy p { background:#f5f3ff; border-left:4px solid #a855f7; border-radius:0 10px 10px 0;
  padding:11px 13px; color:#4c1d95; line-height:1.72; margin:0; }
#img-lightbox { position:fixed; inset:0; z-index:1200; display:none; background:rgba(15,23,42,.92);
  cursor:zoom-out; align-items:center; justify-content:center; padding:24px; }
#img-lightbox.show { display:flex; }
#img-lightbox img { max-width:96vw; max-height:92vh; border-radius:8px; box-shadow:0 10px 50px rgba(0,0,0,.6); }
#img-lightbox .lb-hint { position:fixed; top:16px; right:20px; color:#cbd5e1; font-size:.85rem; }
.return-flash { animation: ovRetFlash 1.6s ease; }
@keyframes ovRetFlash { 0%,100%{ background:transparent; } 25%{ background:#fef9c3; } }
@media (max-width:768px){ #tr-overlay{ right:4px; left:4px !important; width:auto !important; } }
</style>
"""

OVERLAY_HTML = """<div id="tr-overlay" aria-hidden="true">
  <div class="ov-bar"></div>
  <div class="ov-body">
    <div class="ov-sec ov-orig"><div class="ov-label">\U0001F4C4 영어 원문</div><p id="ov-orig-text"></p></div>
    <div class="ov-sec ov-easy" id="ov-easy-sec"><div class="ov-label">\U0001F4A1 쉬운 풀이</div><p id="ov-easy-text"></p></div>
  </div>
</div>
<div id="img-lightbox"><span class="lb-hint">클릭하면 닫힘 (ESC)</span><img alt="확대 이미지"></div>
"""

JS = """<script id="overlay-features-js">
(function(){
  var od=document.getElementById('originals-data');
  var data=od?JSON.parse(od.textContent):null;
  var exEl=document.getElementById('explains-data');
  var ex=exEl?JSON.parse(exEl.textContent):{};
  var ov=document.getElementById('tr-overlay'); if(!ov) return;
  var ovOrig=document.getElementById('ov-orig-text');
  var ovEasy=document.getElementById('ov-easy-text');
  var ovEasySec=document.getElementById('ov-easy-sec');
  var ovEnabled=true, hideTimer=null;
  function getOrig(el){
    if(data && el.dataset.tr && data[el.dataset.tr]!=null) return data[el.dataset.tr];
    var nx=el.nextElementSibling;
    if(nx && nx.classList && nx.classList.contains('orig-hidden')) return nx.textContent;
    return '';
  }
  function getEasy(el){ return (el.dataset.tr && ex[el.dataset.tr]) || ''; }
  function place(el){
    var r=el.getBoundingClientRect(), vh=innerHeight, gap=8, m=8, left, top;
    left=Math.max(m, r.left);
    var spaceBelow=vh-r.bottom-gap-m, spaceAbove=r.top-gap-m;
    ov.style.maxHeight=''; var oh=ov.offsetHeight;
    var below=(oh<=spaceBelow)||(spaceBelow>=spaceAbove);
    if(below){ top=r.bottom+gap; if(oh>spaceBelow) ov.style.maxHeight=Math.max(120,spaceBelow)+'px'; }
    else { if(oh>spaceAbove) ov.style.maxHeight=Math.max(120,spaceAbove)+'px'; oh=ov.offsetHeight; top=r.top-oh-gap; }
    top=Math.min(Math.max(m, top), vh-ov.offsetHeight-m);
    ov.style.left=left+'px'; ov.style.top=top+'px';
  }
  function showOverlay(el){
    if(!ovEnabled) return;
    if(el.classList.contains('active')) return;
    var vp=document.getElementById('vis-preview'); if(vp && vp.style.display==='block') return;
    var o=getOrig(el); if(!o) return;
    ovOrig.textContent=o;
    var ez=getEasy(el);
    if(ez){ ovEasy.textContent=ez; ovEasySec.style.display=''; } else { ovEasySec.style.display='none'; }
    var r=el.getBoundingClientRect(); ov.style.width=Math.round(r.width)+'px';
    ov.scrollTop=0; ov.style.display='block'; place(el);
  }
  function hideOverlay(){ ov.style.display='none'; }
  function cancelHide(){ if(hideTimer){clearTimeout(hideTimer);hideTimer=null;} }
  function scheduleHide(){ cancelHide(); hideTimer=setTimeout(hideOverlay,200); }
  // keep the overlay open while the pointer is over it, so it can be scrolled
  ov.addEventListener('mouseenter', cancelHide);
  ov.addEventListener('mouseleave', scheduleHide);
  document.querySelectorAll('p.tr, li.tr').forEach(function(el){
    el.addEventListener('mouseenter', function(){ cancelHide(); showOverlay(el); });
    el.addEventListener('mousemove', function(){ if(ovEnabled && ov.style.display==='block' && !ov.matches(':hover')) place(el); });
    el.addEventListener('mouseleave', scheduleHide);
  });
  // bottom-right toggle to turn the hover overlay (원문+풀이) on/off
  var tbtn=document.createElement('button'); tbtn.id='ov-toggle-btn'; tbtn.type='button';
  tbtn.textContent='💬 풀이 오버레이 끄기';
  var tc=document.querySelector('.toggle-controls');
  if(tc){ tbtn.style.cssText='background:#7c3aed;'; tc.appendChild(tbtn); }
  else { tbtn.style.cssText='position:fixed;right:20px;bottom:20px;z-index:1300;background:#7c3aed;color:#fff;border:0;border-radius:24px;padding:10px 16px;font-size:.82rem;cursor:pointer;box-shadow:0 4px 12px rgba(124,58,237,.35);font-family:inherit;'; document.body.appendChild(tbtn); }
  tbtn.addEventListener('click', function(){
    ovEnabled=!ovEnabled;
    tbtn.textContent = ovEnabled ? '💬 풀이 오버레이 끄기' : '💬 풀이 오버레이 켜기';
    tbtn.style.opacity = ovEnabled ? '1' : '.6';
    if(!ovEnabled){ cancelHide(); hideOverlay(); }
  });
  var lb=document.getElementById('img-lightbox'), lbImg=lb?lb.querySelector('img'):null;
  if(lb){
    document.querySelectorAll('.pdf-inline-visual img, .visual-wrap img, figure img').forEach(function(img){
      img.style.cursor='zoom-in';
      img.addEventListener('click', function(e){ e.stopPropagation(); lbImg.src=img.src; lb.classList.add('show'); });
    });
    lb.addEventListener('click', function(){ lb.classList.remove('show'); lbImg.src=''; });
    document.addEventListener('keydown', function(e){ if(e.key==='Escape'){ lb.classList.remove('show'); } });
  }
})();
</script>
"""


def read(p):
    for enc in ("utf-8-sig", "utf-8", "cp949", "latin1"):
        try:
            return io.open(p, encoding=enc).read()
        except UnicodeDecodeError:
            continue
    return io.open(p, encoding="utf-8", errors="ignore").read()


def strip_prior(t, strip_explains=False):
    t = re.sub(r'<style id="overlay-features-css">[\s\S]*?</style>\s*', '', t)
    if strip_explains:
        t = re.sub(r'<script type="application/json" id="explains-data">[\s\S]*?</script>\s*', '', t)
    t = re.sub(r'<div id="tr-overlay"[\s\S]*?</div>\s*</div>\s*</div>\s*', '', t)
    t = re.sub(r'<div id="img-lightbox">[\s\S]*?</div>\s*', '', t)
    t = re.sub(r'<script id="overlay-features-js">[\s\S]*?</script>\s*', '', t)
    return t


def process(path, explains_path=None):
    t = read(path)
    # keep existing explains-data unless we are replacing it
    t = strip_prior(t, strip_explains=bool(explains_path))
    # 1) CSS before first </style>
    if '</style>' in t:
        t = t.replace('</style>', '</style>\n' + CSS, 1)
    else:
        t = CSS + t
    # 2) explains-data after originals-data (only if provided + originals-data exists)
    if explains_path and 'id="originals-data"' in t:
        ex = json.load(io.open(explains_path, encoding='utf-8'))
        ex_json = json.dumps(ex, ensure_ascii=False)
        block = '<script type="application/json" id="explains-data">' + ex_json + '</script>\n'
        t = re.sub(r'(<script type="application/json" id="originals-data">[\s\S]*?</script>)',
                   r'\1\n' + block.replace('\\', '\\\\'), t, count=1)
    # 3) overlay+lightbox HTML+JS before </body>
    inject = OVERLAY_HTML + JS
    idx = t.rfind('</body>')
    t = (t[:idx] + inject + '\n' + t[idx:]) if idx != -1 else (t + inject)
    io.open(path, 'w', encoding='utf-8').write(t)
    return f"injected overlay+lightbox -> {path}" + (" (+explains)" if (explains_path and 'explains-data' in t) else "")


def main():
    args = sys.argv[1:]
    explains = None
    files = []
    i = 0
    while i < len(args):
        if args[i] == '--explains':
            explains = args[i + 1]; i += 2
        else:
            files.append(args[i]); i += 1
    for f in files:
        print(process(f, explains))


if __name__ == '__main__':
    main()
