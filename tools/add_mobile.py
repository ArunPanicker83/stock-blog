#!/usr/bin/env python3
"""Phone-first UX pass (idempotent). Needs add_layout.py + add_news.py applied.

Phones (<=900px / <=700px):
- compact Home header; swipeable market strip (index move, open/closed, countdown)
- Home order: header, market strip, Top stories, Today in brief, Top movers, index details
- index board and analyst mix collapse behind a tap; movers show 3 per group + "Show all"
- compact section banners
- News: filter chips stay pinned under the top bar; cards show headline only, tap to expand
All sizes:
- Share button on every story (phone share sheet, else copy link); shared links
  (?s=<id>#news) open and highlight that story
- "New" badge on stories added since the reader's last visit (time kept in this browser only)

Usage: python3 tools/add_mobile.py <page.html>
"""
import sys

MARK = "/* mobile:v1 */"

CSS = MARK + r"""
.nshare{all:unset;cursor:pointer;display:inline-flex;align-items:center;gap:5px;font:600 13px var(--ft);color:var(--accent);border:1px solid var(--line);border-radius:999px;padding:4px 10px;margin-left:auto}
.nshare svg{width:14px;height:14px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.nshare:hover{border-color:var(--accent)}.nshare:focus-visible{outline:2px solid var(--accent)}
.newb{font:700 11px var(--ft);text-transform:uppercase;letter-spacing:.04em;border-radius:5px;padding:2px 7px;background:var(--upbg);color:var(--up)}
.ni.hl{border-color:var(--accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 25%,transparent)}
.toast{position:fixed;left:50%;bottom:calc(24px + env(safe-area-inset-bottom,0px));transform:translate(-50%,20px);opacity:0;z-index:60;background:#0d1430;color:#fff;border:1px solid #4f46e5;border-radius:999px;padding:10px 18px;font:600 14px var(--ft);pointer-events:none;transition:opacity .2s,transform .2s}
.toast.on{opacity:1;transform:translate(-50%,0)}
.mstrip{display:none}
@media(max-width:900px){
 .toast{bottom:calc(86px + env(safe-area-inset-bottom,0px))}
 /* Home: compact header + new order */
 .view[data-view=home]:not([hidden]){display:flex;flex-direction:column}
 .view[data-view=home]>.zone{order:5}
 .view[data-view=home] .strip{padding-top:14px;padding-bottom:14px}
 .view[data-view=home] .strip .eyebrow,.view[data-view=home] .strip h1{display:none}
 .view[data-view=home] .strip .in{gap:0}
 .view[data-view=home] #dateline{font-size:15px}
 .view[data-view=home] .dataline{margin:2px 0 0;font-size:12.5px}
 /* market strip */
 .mstrip{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-inline:16px;padding:14px 16px 4px;scrollbar-width:none;-webkit-overflow-scrolling:touch}
 .mstrip::-webkit-scrollbar{display:none}
 .msc{flex:0 0 auto;min-width:148px;scroll-snap-align:start;display:grid;gap:3px;text-decoration:none;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:14px;padding:11px 14px}
 .msc:active{transform:scale(.98)}
 .msc .t{display:flex;align-items:center;gap:7px;font:600 15px var(--fd)}
 .msc .p{font:700 22px var(--fd);letter-spacing:-.01em}
 .msc .s{font-size:12px;color:var(--muted);white-space:nowrap}
 .msc.open{border-color:color-mix(in srgb,var(--up) 55%,var(--line))}
 .tops{padding-top:14px}
 .zone #hours{display:none}
 /* collapsible panels */
 .zone .panel>h2{display:flex;align-items:center;justify-content:space-between;gap:10px;cursor:pointer;margin:0}
 .zone .panel>h2::after{content:"";width:9px;height:9px;flex:none;border-right:2px solid var(--muted);border-bottom:2px solid var(--muted);transform:rotate(45deg) translate(-2px,-2px);transition:transform .15s}
 .zone .panel.shut>h2::after{transform:rotate(-45deg)}
 .zone .panel.shut>:not(h2){display:none}
 .zone .panel>h2+.sub{margin-top:6px}
 .zone .top2{gap:12px}.zone{padding-block:16px 20px}
 /* movers: 3 per group */
 #movers.lim .mrw.xm{display:none}
 .mvall{display:block;width:100%;margin-top:10px;font:600 14px var(--ft);color:var(--accent);background:transparent;border:1px solid var(--line);border-radius:10px;padding:10px;cursor:pointer}
 /* brief: 2 bullets per market */
 #hbrief .bl li:nth-child(n+3){display:none}
 /* banners */
 .vband{padding-top:14px!important;padding-bottom:14px!important}
 .vband .eyebrow{display:none}.vband p{display:none}.vband h1{font-size:24px!important}
 /* news filters pinned under the top bar */
 .nfil{position:sticky;top:54px;z-index:9;background:var(--bg);margin:0 -16px 10px;padding:10px 16px 6px;border-bottom:1px solid var(--line)}
 .nwrap{padding-top:6px}
 .nfil{gap:6px}.nfil .ncount{display:none}
 .nrow button{min-height:32px;padding:4px 11px;font-size:13px}
 .tops .panel{padding:14px}.tops .tli{padding:10px 12px}
}
@media(max-width:700px){
 .ni{cursor:pointer;gap:5px}
 .ni h3{display:flex;align-items:flex-start;gap:10px}
 .ni h3 a{flex:1}
 .ni h3::after{content:"";flex:none;width:8px;height:8px;margin-top:8px;border-right:2px solid var(--muted);border-bottom:2px solid var(--muted);transform:rotate(45deg);transition:transform .15s}
 .ni.open h3::after{transform:rotate(-135deg);margin-top:12px}
 .ni:not(.open)>p,.ni:not(.open) .mt .stk{display:none}
 .ni.open{border-color:color-mix(in srgb,var(--accent) 45%,var(--line))}
 .ni .mt{gap:6px 12px}
}
"""

SHARE_SVG = """<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7"/><path d="M12 3v12M7 8l5-5 5 5"/></svg>"""

NEWS_JS = r"""const LASTSEEN=(()=>{let v=0;try{v=+localStorage.getItem('ipulse-seen')||0;}catch(_){}return v;})();
 setTimeout(()=>{try{localStorage.setItem('ipulse-seen',String(Date.now()));}catch(_){}},8000);
 function isNew(n){return LASTSEEN>0&&Date.parse(n.t)>LASTSEEN;}
 const SHARE_SVG='""" + SHARE_SVG + r"""';
 function toast(m){let t=document.getElementById('toast');if(!t){t=document.createElement('div');t.id='toast';t.className='toast';t.setAttribute('role','status');document.body.appendChild(t);}
  t.textContent=m;t.classList.add('on');clearTimeout(t._h);t._h=setTimeout(()=>t.classList.remove('on'),2200);}
 function shareUrl(n){return 'https://investpulse.uk/news/'+String(n.id).toLowerCase().replace(/[^a-z0-9-]+/g,'-').replace(/^-+|-+$/g,'')+'/';}
 document.addEventListener('click',e=>{const b=e.target.closest('.nshare');if(b){e.preventDefault();const n=NEWS.find(x=>String(x.id)===b.dataset.share);if(!n)return;const u=shareUrl(n);
   if(navigator.share){navigator.share({title:n.h,text:n.h+' · InvestPulse',url:u}).catch(()=>{});}
   else if(navigator.clipboard){navigator.clipboard.writeText(u).then(()=>toast('Link copied'),()=>toast(u));}else toast(u);return;}
  const a=e.target.closest('.ni');if(!a||!window.matchMedia('(max-width:700px)').matches)return;
  if(e.target.closest('button,.mt a'))return;
  const hl=e.target.closest('h3 a');if(hl&&a.classList.contains('open'))return;
  e.preventDefault();a.classList.toggle('open');});
 (function(){const s=window.__ipS;if(!s)return;const i=NEWS.findIndex(x=>String(x.id)===s);if(i<0)return;
  setTimeout(()=>{try{if(NS.n<=i){NS.n=i+1;if(typeof drawNews==='function')drawNews();}}catch(_){}
  if(!/^#\/?news/.test(location.hash))location.hash='#news';
  let tries=0;function go(){const el=document.querySelector('.ni[data-id="'+(window.CSS&&CSS.escape?CSS.escape(s):s)+'"]');
   if(el){el.classList.add('open','hl');el.scrollIntoView({block:'center'});setTimeout(()=>el.classList.remove('hl'),4000);}else if(++tries<20)setTimeout(go,150);}
  setTimeout(go,350);},0);})();
 function item(n){"""

TAIL_JS = r"""<script>
/* mobile:v1 home market strip, collapsible panels, movers limit */
(function(){
 const home=document.querySelector('.view[data-view=home]');if(!home)return;
 const strip=document.createElement('nav');strip.className='mstrip';strip.setAttribute('aria-label','Markets today');
 const hdr=home.querySelector('.strip');if(hdr)hdr.after(strip);else home.prepend(strip);
 const IDS=['us','uk','in'];
 function drawStrip(){const cols=[...document.querySelectorAll('#hbrief .bcol')],hrs=[...document.querySelectorAll('#hours .hr')];
  let h='';cols.forEach((c,i)=>{const name=(c.querySelector('h3')||{}).firstChild;const pc=c.querySelector('h3 .pc');const open=!!c.querySelector('.stat.open');
   const cd=hrs[i]?(hrs[i].querySelector('.cds')||hrs[i].querySelector('.cd')||{}).textContent||'':'';
   h+='<a class="msc'+(open?' open':'')+'" href="#'+(IDS[i]||'us')+'"><span class="t"><span class="dot'+(open?' live':'')+'"></span>'+(name?name.textContent:'')+'</span>'+
    '<span class="p num '+(pc?pc.className.replace(/.*\b(up|down|flat)\b.*/,'$1'):'')+'">'+(pc?pc.textContent:'')+'</span><span class="s">'+(open?'Open · ':'Closed · ')+cd.replace(/^(Opens|Closes)/,m=>m.toLowerCase()).replace(/^./,c=>c.toUpperCase())+'</span></a>';});
  if(strip.innerHTML!==h)strip.innerHTML=h;}
 function limMovers(){const mv=document.getElementById('movers');if(!mv)return;mo.disconnect();
  let k=0;[...mv.children].forEach(el=>{if(el.tagName==='H3')k=0;else if(el.classList.contains('mrw')){el.classList.toggle('xm',k>=3);k++;}});
  if(!mv.querySelector('.mvall')){const b=document.createElement('button');b.type='button';b.className='mvall';mv.appendChild(b);
   b.addEventListener('click',()=>{mv.classList.toggle('lim');b.textContent=mv.classList.contains('lim')?'Show all movers':'Show fewer';});}
  if(!mv.dataset.lim){mv.dataset.lim='1';mv.classList.add('lim');}
  mv.querySelector('.mvall').textContent=mv.classList.contains('lim')?'Show all movers':'Show fewer';
  watch();}
 const mo=new MutationObserver(()=>{drawStrip();limMovers();});
 function watch(){['hbrief','hours','movers'].forEach(id=>{const el=document.getElementById(id);if(el)mo.observe(el,{childList:true,subtree:true,characterData:true});});}
 drawStrip();limMovers();
 document.querySelectorAll('.zone .panel').forEach(p=>{const h=p.querySelector(':scope>h2');if(!h)return;
  if(window.matchMedia('(max-width:900px)').matches)p.classList.add('shut');
  h.setAttribute('role','button');h.tabIndex=0;h.setAttribute('aria-expanded',String(!p.classList.contains('shut')));
  const t=()=>{if(!window.matchMedia('(max-width:900px)').matches)return;p.classList.toggle('shut');h.setAttribute('aria-expanded',String(!p.classList.contains('shut')));};
  h.addEventListener('click',t);h.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();t();}});});
})();
</script>"""


def patch(s):
    if MARK in s:
        return s
    R = [
        (" function item(n){", NEWS_JS),
        ("""return '<article class="ni"><div class="tg">'+(n.top?""",
         """return '<article class="ni'+(isNew(n)?' new':'')+'" data-id="'+esc(n.id)+'"><div class="tg">'+(isNew(n)?'<span class="newb">New</span>':'')+(n.top?"""),
        ("""+(stkBtns(n)?'<span class="stk">'+stkBtns(n)+'</span>':'')+'</div></article>';}""",
         """+(stkBtns(n)?'<span class="stk">'+stkBtns(n)+'</span>':'')+'<button type="button" class="nshare" data-share="'+esc(n.id)+'" aria-label="Share this story">'+SHARE_SVG+'Share</button></div></article>';}"""),
    ]
    for a, b in R:
        assert s.count(a) == 1, (a[:60], s.count(a))
        s = s.replace(a, b)
    i = s.index("/* news:v2")
    s = s[:i] + CSS + s[i:]
    k = s.index("<body>") + len("<body>")
    s = s[:k] + "\n<script>try{window.__ipS=new URLSearchParams(location.search).get('s')}catch(_){}</script>" + s[k:]
    j = s.rindex("</body>") if "</body>" in s else len(s)
    return s[:j] + TAIL_JS + "\n" + s[j:]


if __name__ == "__main__":
    p = sys.argv[1]
    out = patch(open(p, encoding="utf-8").read())
    open(p, "w", encoding="utf-8").write(out)
    print("add_mobile: ok")
