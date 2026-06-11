# -*- coding: utf-8 -*-
"""Append a non-invasive 'noise folding' enhancer to each 01_*.html.

Requirement (task 3): when the user clicks a translated paragraph and the
English original is revealed, low-readability junk segments — long digit/symbol
runs, broken formula fragments, coordinate dumps, abnormally long no-space
tokens — should be collapsed behind a small '⊕ 원문 일부 더보기' button instead
of dumping inline. Normal prose (even if PDF-extraction removed spaces) stays
visible, per the user's "잡음만 접기" choice.

Design constraints:
- DO NOT touch the existing toggle JS, the originals-data <script>, or any
  data-tr element. The completeness audit must stay PASS.
- Works regardless of how each folder renders originals (createElement +
  insertBefore, getElementById('orig-N'), or data-orig). We attach a
  MutationObserver that post-processes any `.orig-hidden` / `[id^=orig-]`
  block the moment it becomes visible, wrapping junk spans in <details>.
- Idempotent: guarded by a script id; re-running replaces the old block.
"""
from __future__ import annotations
import re, glob, os, sys

ROOT = r"c:\_proj\study_for_article_of_ai"
MARKER = "noise-folding-enhancer"

ENHANCER = r"""
<style id="noise-folding-css">
.nf-junk{display:inline;}
.nf-junk>summary{cursor:pointer;color:#0d9488;font-size:.82em;font-style:normal;
  background:#ecfeff;border:1px dashed #67e8f9;border-radius:5px;padding:0 6px;margin:0 2px;
  display:inline-block;list-style:none;}
.nf-junk>summary::-webkit-details-marker{display:none;}
.nf-junk[open]>summary{color:#64748b;background:#f1f5f9;border-color:#cbd5e1;}
.nf-junk .nf-body{display:block;white-space:pre-wrap;word-break:break-all;
  background:#f8fafc;border-left:3px solid #cbd5e1;padding:6px 10px;margin:4px 0;
  font-size:.9em;color:#475569;}
</style>
<script id="noise-folding-enhancer">
(function(){
  // A run of >=24 chars that is dominated by digits/symbols/coordinates with
  // almost no real words = junk worth collapsing. Tuned for "잡음만 접기".
  function isJunk(text){
    var s=text.trim();
    if(s.length<24) return false;
    var letters=(s.match(/[A-Za-z가-힣]/g)||[]).length;
    var digits=(s.match(/[0-9]/g)||[]).length;
    var symbols=(s.match(/[^0-9A-Za-z가-힣\s]/g)||[]).length;
    var L=s.length;
    if(digits/L>0.35) return true;                 // number-dump
    if((digits+symbols)/L>0.5) return true;         // coord/formula fragment
    if(letters/L<0.45 && (digits+symbols)>8) return true;
    // a single absurdly long no-space token (broken ligature run)
    var longtok=(s.match(/\S{60,}/g)||[]).length>0 && letters/L<0.7;
    return longtok && (digits+symbols)>6;
  }
  // Split a revealed original into prose vs junk chunks, wrapping junk in <details>.
  function fold(el){
    if(el.dataset.nfDone) return;
    el.dataset.nfDone="1";
    var raw=el.textContent;
    if(!raw || raw.length<40) return;
    // chunk by whitespace runs of length>=1, but keep separators
    var parts=raw.split(/(\s{2,}|\n+)/);
    // group consecutive tokens; detect junk on sliding windows of ~80 chars
    var segs=raw.split(/(?<=[\.\)\]])\s+|\n+/);
    if(segs.length<2){ segs=[raw]; }
    var anyJunk=segs.some(isJunk);
    if(!anyJunk) return;                            // nothing to fold
    var frag=document.createDocumentFragment();
    segs.forEach(function(seg,i){
      if(i>0) frag.appendChild(document.createTextNode(" "));
      if(isJunk(seg)){
        var d=document.createElement("details");
        d.className="nf-junk";
        var sm=document.createElement("summary");
        sm.textContent="⊕ 원문 일부 더보기";
        var bd=document.createElement("span");
        bd.className="nf-body";
        bd.textContent=seg;
        d.appendChild(sm); d.appendChild(bd);
        frag.appendChild(d);
      } else {
        frag.appendChild(document.createTextNode(seg));
      }
    });
    el.textContent="";
    el.appendChild(frag);
  }
  function scan(root){
    var nodes=(root||document).querySelectorAll(
      ".orig-hidden, [id^='orig-'], .orig-text, .original");
    nodes.forEach(function(n){
      // only fold when it actually holds revealed text
      if(n.textContent && n.textContent.trim().length>0) fold(n);
    });
  }
  // initial pass (covers data-orig pre-filled blocks)
  if(document.readyState!=="loading") scan(document);
  else document.addEventListener("DOMContentLoaded",function(){scan(document);});
  // observe dynamically inserted/revealed originals
  var mo=new MutationObserver(function(muts){
    muts.forEach(function(m){
      m.addedNodes && m.addedNodes.forEach&&m.addedNodes.forEach(function(node){
        if(node.nodeType===1){
          if(node.matches&&node.matches(".orig-hidden,[id^='orig-'],.orig-text,.original")) fold(node);
          scan(node);
        }
      });
      if(m.type==="attributes"&&m.target&&m.target.classList&&
         m.target.classList.contains("orig-hidden")) fold(m.target);
    });
  });
  mo.observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:["class","style"]});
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


def process(path):
    t = read(path)
    name = os.path.basename(os.path.dirname(path))
    # remove any previous enhancer (idempotent) — both the css and the js block
    t = re.sub(r'<style id="noise-folding-css">[\s\S]*?</style>\s*', '', t)
    t = re.sub(r'<script id="noise-folding-enhancer">[\s\S]*?</script>\s*', '', t)
    idx = t.rfind("</body>")
    if idx == -1:
        t = t + ENHANCER
    else:
        t = t[:idx] + ENHANCER + "\n" + t[idx:]
    open(path, "w", encoding="utf-8").write(t)
    return f"{name}: enhancer added"


def main():
    weeks = [a for a in sys.argv[1:] if a.startswith("w")] or [f"w{i}" for i in range(1, 23)]
    out = []
    for w in weeks:
        fs = glob.glob(os.path.join(ROOT, w, "01_*.html"))
        if not fs:
            out.append(f"{w}: no 01_ file"); continue
        out.append(process(fs[0]))
    print("\n".join(out))


if __name__ == "__main__":
    main()
