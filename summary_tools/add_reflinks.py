#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""w4-style 시각자료 상호 참조 링크 (ref-link): 본문의 'Figure N.M / 그림 N.M /
Table N.M / 표 N.M'을 해당 그림·표로 점프하는 링크로 만들고, 클릭 시 돌아가기
버튼 + 링크 호버 시 미리보기 썸네일을 제공한다. 멱등(마커 가드)."""
import re, io, sys

CSS = """<style id="reflink-css">
a.ref-link { color:#0d9488; text-decoration:none; border-bottom:1px dashed #5eead4; font-weight:600; cursor:pointer; }
a.ref-link:hover { background:#ccfbf1; }
#vis-preview { position:fixed; top:0; left:0; z-index:1100; display:none; pointer-events:none; background:#fff;
  border:1px solid #0d9488; border-radius:12px; padding:8px; box-shadow:0 14px 40px -6px rgba(15,118,110,.5); max-width:min(520px,92vw); }
#vis-preview .vp-cap { font-size:.72rem; font-weight:700; color:#0f766e; margin-bottom:5px; }
#vis-preview img { display:block; max-width:100%; max-height:44vh; height:auto; border-radius:6px; }
.back-to-text { display:block; margin:10px auto; background:#0d9488; color:#fff; border:0; border-radius:20px;
  padding:9px 18px; font-size:.9rem; cursor:pointer; box-shadow:0 3px 10px rgba(13,148,136,.3); }
.back-to-text:hover { background:#0f766e; }
.return-flash, .tr.return-flash { animation: rlFlash 1.6s ease; }
@keyframes rlFlash { 0%,100%{ background:transparent; } 25%{ background:#fef9c3; } }
</style>
"""

HTMLJS = """<div id="vis-preview"><div class="vp-cap"></div><img alt="시각자료 미리보기"></div>
<script id="reflink-js">
(function(){
  var ov=document.getElementById('tr-overlay');
  var vp=document.getElementById('vis-preview'), vpImg=vp.querySelector('img'), vpCap=vp.querySelector('.vp-cap');
  var _backBtn=null,_returnEl=null;
  function clearBack(){ if(_backBtn){_backBtn.remove();_backBtn=null;} }
  function addBack(target){
    clearBack();
    var b=document.createElement('button'); b.className='back-to-text'; b.textContent='↩ 읽던 곳으로 돌아가기';
    var r=target.getBoundingClientRect();
    if((innerHeight-r.bottom)>=r.top) target.parentNode.insertBefore(b,target.nextSibling);
    else target.parentNode.insertBefore(b,target);
    _backBtn=b;
    b.addEventListener('click',function(){
      if(_returnEl){ _returnEl.scrollIntoView({behavior:'smooth',block:'center'});
        _returnEl.classList.add('return-flash'); setTimeout(function(){_returnEl.classList.remove('return-flash');},1600); }
      clearBack();
    });
  }
  function hidePrev(){ vp.style.display='none'; }
  document.addEventListener('click',function(e){
    var a=e.target.closest('a.ref-link'); if(!a) return;
    var id=(a.getAttribute('href')||'').replace('#',''); var tgt=document.getElementById(id); if(!tgt) return;
    e.preventDefault();
    _returnEl=a.closest('.tr,.part-summary,p,li')||a;
    if(ov) ov.style.display='none'; hidePrev();
    tgt.scrollIntoView({behavior:'smooth',block:'center'});
    setTimeout(function(){ addBack(tgt); },380);
  });
  document.querySelectorAll('a.ref-link').forEach(function(a){
    a.addEventListener('mouseenter',function(){
      var id=(a.getAttribute('href')||'').replace('#',''); var tgt=document.getElementById(id); if(!tgt) return;
      var img=tgt.querySelector('img'); if(!img) return;
      if(ov) ov.style.display='none';
      vpImg.src=img.src;
      var cap=tgt.querySelector('figcaption'); vpCap.textContent=cap?cap.textContent.trim():a.textContent;
      vp.style.display='block';
      var r=a.getBoundingClientRect(),pw=vp.offsetWidth,ph=vp.offsetHeight,gap=10,mg=8;
      var left=Math.min(Math.max(mg,r.left),innerWidth-pw-mg);
      var top=(innerHeight-r.bottom>=ph+gap)?r.bottom+gap:Math.max(mg,r.top-ph-gap);
      vp.style.left=left+'px'; vp.style.top=top+'px';
    });
    a.addEventListener('mouseleave',hidePrev);
  });
})();
</script>
"""


def caption_num(figblock):
    m = re.search(r'<details class="pdf-caption">[\s\S]*?<p>\s*(Figure|Table)\s+(\d+\.\d+|\d+)', figblock)
    if not m:
        m = re.search(r"핵심 캡션은 &#x27;(Figure|Table)\s+(\d+\.\d+|\d+)", figblock)
    return (m.group(1) + ' ' + m.group(2)) if m else None


def process(path):
    t = io.open(path, encoding='utf-8').read()
    # strip prior
    t = re.sub(r'<style id="reflink-css">[\s\S]*?</style>\s*', '', t)
    t = re.sub(r'<div id="vis-preview">[\s\S]*?</div>\s*', '', t)
    t = re.sub(r'<script id="reflink-js">[\s\S]*?</script>\s*', '', t)
    t = re.sub(r'<a class="ref-link" href="#[^"]*">([\s\S]*?)</a>', r'\1', t)  # unwrap prior links

    # 1) assign ids to figures by caption number (first occurrence per number).
    #    id-aware: reuse an existing <figure id="..."> instead of double-adding.
    numid = {}
    def add_id(m):
        block = m.group(0)
        num = caption_num(block)
        if not num:
            return block
        existing = re.search(r'<figure\b[^>]*\sid="([^"]+)"', block)
        if num in numid:
            return block  # keep first occurrence as the anchor
        sid = 'vis-' + num.replace(' ', '-').replace('.', '-')
        numid[num] = existing.group(1) if existing else sid
        if existing:
            return block  # already has an id; just record it
        return re.sub(r'<figure\b', '<figure id="%s"' % sid, block, count=1)
    t = re.sub(r'<figure\b[^>]*?pdf-inline-visual[\s\S]*?</figure>', add_id, t)

    # 2) linkify references inside p.tr only
    cnt = [0]
    def rep_ref(mm):
        kind, n = mm.group(1), mm.group(2)
        ek = 'Figure' if kind in ('그림', 'Figure') else 'Table'
        key = ek + ' ' + n
        sid = numid.get(key)
        if not sid:
            return mm.group(0)
        cnt[0] += 1
        return '<a class="ref-link" href="#%s">%s</a>' % (sid, mm.group(0))
    def linkify_p(pm):
        inner = pm.group(2)
        inner = re.sub(r'(그림|Figure|표|Table)\s*(\d+\.\d+|\d+)', rep_ref, inner)
        return '<p class="tr"%s>%s</p>' % (pm.group(1), inner)
    t = re.sub(r'<p class="tr"([^>]*)>([\s\S]*?)</p>', linkify_p, t)

    # 3) CSS + HTML/JS
    t = t.replace('</style>', '</style>\n' + CSS, 1)
    idx = t.rfind('</body>')
    t = t[:idx] + HTMLJS + '\n' + t[idx:]
    io.open(path, 'w', encoding='utf-8').write(t)
    return '%s: %d figures id-ed, %d ref-links created' % (path.split('\\')[-1], len(numid), cnt[0])


if __name__ == '__main__':
    files = [a for a in sys.argv[1:]]
    if not files:
        base = r'c:\_proj\study_for_article_of_ai\w5'
        files = [base + r'\01_한글번역.html', base + r'\한글번역_전체완역.html']
    for f in files:
        print(process(f))
