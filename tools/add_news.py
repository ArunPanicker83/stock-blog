#!/usr/bin/env python3
"""News hub for the Daily Stock Market Blog / investpulse.uk (idempotent).

Adds a "News" section (filters by region and sector, grouped by day, links to
covered stocks), a "Top stories" panel on Home, a sidebar / bottom-bar entry
and #news/<region>/<sector> addresses. News lives in the page data as a
top-level "news" list:
  {id, h: headline, s: summary, r: region, sec: sector, src: source name,
   u: source URL, t: ISO time (UTC), tk: [[market, ticker], ...], top?: 1, paid?: 1}
Needs add_layout.py applied first.

Usage: python3 tools/add_news.py <page.html> [news.json to seed if the page has none]
"""
import json
import re
import sys

MARK = "/* news:v1 */"

CSS = MARK + r"""
.nwrap{padding-block:18px 24px}
.nfil{display:grid;gap:10px;margin-bottom:14px}
.nfil .lab{flex:none;font:600 12px var(--ft);text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin-right:4px}
.nrow{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.nrow button{font:600 14px var(--ft);color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:999px;padding:6px 13px;cursor:pointer;min-height:36px}
.nrow button small{font-weight:500;color:var(--muted);margin-left:4px}
.nrow button[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}.nrow button[aria-pressed=true] small{color:inherit;opacity:.7}
.nrow button:disabled{opacity:.45;cursor:default}
.ncount{font-size:14px;color:var(--muted);margin:4px 0 0}
.nday{font:600 13px var(--ft);text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:22px 0 8px;padding-bottom:6px;border-bottom:1px solid var(--line)}
.nlist{display:grid;gap:12px}
.ni{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;display:grid;gap:6px}
.ni .tg{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.ni .tg button{all:unset;cursor:pointer;font:700 11px var(--ft);letter-spacing:.04em;text-transform:uppercase;border-radius:5px;padding:2px 7px;background:var(--zone);color:var(--accent)}
.ni .tg button.sec{color:var(--muted)}
.ni .tg .top{font:700 11px var(--ft);text-transform:uppercase;letter-spacing:.04em;border-radius:5px;padding:2px 7px;background:linear-gradient(90deg,#6366f1,#14b8a6);color:#fff}
.ni h3{font:600 19px/1.3 var(--fd);letter-spacing:-.01em;margin:2px 0 0}
.ni h3 a{color:var(--ink);text-decoration:none}.ni h3 a:hover{text-decoration:underline}
.ni p{margin:0;font-size:15.5px;line-height:1.55}
.ni .mt{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;font-size:13px;color:var(--muted)}
.ni .mt a{font-weight:600}
.ni .paid{font-weight:700;color:var(--H)}
.ni .stk{display:flex;flex-wrap:wrap;gap:6px}
.ni .stk button{all:unset;cursor:pointer;font:700 12px var(--ft);border:1px solid var(--line);border-radius:6px;padding:2px 8px;color:var(--accent)}
.ni .stk button:hover{border-color:var(--accent)}
.nmore{display:block;margin:16px auto 0}
.tops{padding-block:22px 4px}
.tops .panel{padding:18px 20px}
.tops .th{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin-bottom:6px}
.tops .th a{font-weight:600;font-size:14px;text-decoration:none}
.tlist{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:12px}
.tli{all:unset;box-sizing:border-box;cursor:pointer;display:grid;gap:4px;padding:12px 14px;border:1px solid var(--line);border-radius:10px;background:var(--zone)}
.tli:hover{border-color:var(--accent)}.tli:focus-visible{outline:2px solid var(--accent)}
.tli b{font:600 16px/1.3 var(--fd)}.tli span{font-size:12.5px;color:var(--muted)}
/* news:v2 sidebar filters */
.nnews{margin-top:2px}
.ngh{all:unset;box-sizing:border-box;cursor:pointer;display:flex;align-items:center;gap:6px;width:100%;font:700 11px var(--ft);letter-spacing:.08em;text-transform:uppercase;color:#8f9bc4;padding:8px 10px 4px}
.ngh::after{content:"▾";margin-left:auto;font-size:11px;transition:transform .15s}.ngh[aria-expanded=false]::after{transform:rotate(-90deg)}
.ngh:hover{color:#fff}.ngh:focus-visible{outline:2px solid #818cf8;border-radius:6px}
.ngl[hidden]{display:none}
.nnews a{display:flex;align-items:center;gap:8px;color:#c7d2fe;text-decoration:none;font:500 14px var(--ft);padding:6px 10px;border-radius:8px}
.nnews a:hover{background:rgba(255,255,255,.07);color:#fff}
.nnews a[aria-current=true]{background:rgba(255,255,255,.12);color:#fff;font-weight:700}
.nnews a .v{margin-left:auto;font-size:12px;color:#8f9bc4;font-variant-numeric:tabular-nums}.nnews a[aria-current=true] .v{color:#fff}
.nnews a.zero{opacity:.45}
.nclr{font:600 14px var(--ft);color:var(--accent);background:transparent;border:1px solid var(--line);border-radius:8px;padding:6px 12px;cursor:pointer;margin-left:10px}
@media(min-width:901px){.nfil .nrow{display:none}.nfil{margin-bottom:4px}}
@media(max-width:700px){.tlist .tli:nth-child(n+4){display:none}.nfil .lab{display:none}.ni{padding:14px}.ni h3{font-size:17px}.ni p{font-size:15px}.nrow{flex-wrap:nowrap;overflow-x:auto;padding-bottom:4px;scrollbar-width:none}.nrow button{flex:none}}
"""

JS = r"""
 /* news:v1 — news hub */
 const NEWS=(Array.isArray(data.news)?data.news:[]).filter(n=>n&&n.h&&n.t&&Date.now()-Date.parse(n.t)<=15*864e5).sort((a,b)=>Date.parse(b.t)-Date.parse(a.t));
 const REG=[["all","All regions"],["global","Global"],["americas","Americas"],["europe","Europe & UK"],["india","India"],["apac","Asia-Pacific"],["mea","Middle East & Africa"]];
 const SEC=[["all","All sectors"],["markets","Markets"],["economy","Economy & central banks"],["tech","Tech"],["finance","Banks & finance"],["energy","Energy & commodities"],["health","Healthcare"],["consumer","Consumer & retail"],["industrials","Industrials & defence"]];
 const RN=Object.fromEntries(REG),SN=Object.fromEntries(SEC);
 const NS={r:"all",s:"all",n:20};
 const ago=t=>{const m=Math.round((Date.now()-Date.parse(t))/60000);if(m<60)return Math.max(1,m)+" min ago";if(m<1440)return Math.round(m/60)+" h ago";return new Date(t).toLocaleDateString("en-GB",{weekday:"short",day:"numeric",month:"short"});};
 const dayKey=t=>new Date(t).toLocaleDateString("en-GB",{weekday:"long",day:"numeric",month:"long"});
 const stkBtns=n=>(n.tk||[]).map(x=>{const f=findStock(x[0]+"|"+x[1]);return f?'<button data-open="'+esc(x[0]+"|"+x[1])+'" title="'+esc(f.s.n)+'">'+esc(x[1])+'</button>':'';}).join("");
 function item(n){return '<article class="ni"><div class="tg">'+(n.top?'<span class="top">Top story</span>':'')+'<button data-nr="'+esc(n.r)+'">'+esc(RN[n.r]||n.r)+'</button><button class="sec" data-ns="'+esc(n.sec)+'">'+esc(SN[n.sec]||n.sec)+'</button></div>'+
  '<h3><a href="'+esc(n.u)+'" target="_blank" rel="noopener">'+esc(n.h)+'</a></h3><p>'+esc(n.s)+'</p>'+
  '<div class="mt"><span>'+esc(ago(n.t))+'</span><a href="'+esc(n.u)+'" target="_blank" rel="noopener">'+esc(n.src||"Source")+' ↗</a>'+(n.paid?'<span class="paid">Subscription</span>':'')+(stkBtns(n)?'<span class="stk">'+stkBtns(n)+'</span>':'')+'</div></article>';}
 const nv=document.createElement('div');nv.className='band nwrap';
 nv.innerHTML='<div class="in"><div class="nfil"><div class="nrow" id="nreg" role="group" aria-label="Region"></div><div class="nrow" id="nsec" role="group" aria-label="Sector"></div><p class="ncount" id="ncount"></p></div><div id="nlist"></div></div>';
 const newsView=mkView('news',[]);
 newsView.innerHTML='<header class="strip band vband"><div class="in"><div class="eyebrow">Global · by region and sector</div><h1>News</h1><p>Business and market news from around the world, summarised in plain English with a link to every source.</p></div></header>';
 newsView.appendChild(nv);
 views.insertBefore(newsView,V.markets);
 function readNewsHash(){const p=(location.hash||"").replace(/^#\/?/,"").split("/");if(p[0]!=="news")return;NS.r=RN[p[1]]?p[1]:"all";NS.s=SN[p[2]]?p[2]:"all";}
 function setNewsHash(){const h="#news"+(NS.r!=="all"||NS.s!=="all"?"/"+NS.r+(NS.s!=="all"?"/"+NS.s:""):"");try{history.replaceState(null,"",location.pathname+location.search+h);}catch(_){}}
 function drawNews(){const cnt=(r,s)=>NEWS.filter(n=>(r==="all"||n.r===r)&&(s==="all"||n.sec===s)).length;
  document.getElementById('nreg').innerHTML='<span class="lab">Region</span>'+REG.map(([k,l])=>{const c=cnt(k,NS.s);return '<button type="button" data-fr="'+k+'" aria-pressed="'+(NS.r===k)+'"'+(c||k==="all"?'':' disabled')+'>'+esc(l)+'<small>'+c+'</small></button>';}).join("");
  document.getElementById('nsec').innerHTML='<span class="lab">Sector</span>'+SEC.map(([k,l])=>{const c=cnt(NS.r,k);return '<button type="button" data-fs="'+k+'" aria-pressed="'+(NS.s===k)+'"'+(c||k==="all"?'':' disabled')+'>'+esc(l)+'<small>'+c+'</small></button>';}).join("");
  const xs=NEWS.filter(n=>(NS.r==="all"||n.r===NS.r)&&(NS.s==="all"||n.sec===NS.s));
  document.getElementById('ncount').textContent=xs.length+' stor'+(xs.length===1?'y':'ies')+(NS.r!=="all"?' · '+RN[NS.r]:'')+(NS.s!=="all"?' · '+SN[NS.s]:'')+(NEWS.length?' · updated '+ago(NEWS[0].t):'');
  if(!xs.length){document.getElementById('nlist').innerHTML='<p class="empty">No stories for this combination yet. Try another region or sector.</p>';return;}
  let out="",last="";xs.slice(0,NS.n).forEach(n=>{const k=dayKey(n.t);if(k!==last){if(last)out+='</div>';out+='<h2 class="nday">'+esc(k)+'</h2><div class="nlist">';last=k;}out+=item(n);});
  out+='</div>'+(xs.length>NS.n?'<button type="button" class="showmore nmore" id="nmore">Show '+Math.min(20,xs.length-NS.n)+' more</button>':'');
  document.getElementById('nlist').innerHTML=out;}
 nv.addEventListener('click',e=>{const r=e.target.closest('[data-fr]'),s=e.target.closest('[data-fs]');
  if(r){NS.r=r.dataset.fr;NS.n=20;setNewsHash();drawNews();return;}if(s){NS.s=s.dataset.fs;NS.n=20;setNewsHash();drawNews();return;}
  if(e.target.closest('#nmore')){NS.n+=20;drawNews();return;}
  const tr=e.target.closest('[data-nr]'),ts=e.target.closest('[data-ns]');if(tr){NS.r=tr.dataset.nr;NS.s="all";NS.n=20;setNewsHash();drawNews();window.scrollTo(0,0);return;}if(ts){NS.s=ts.dataset.ns;NS.r="all";NS.n=20;setNewsHash();drawNews();window.scrollTo(0,0);}});
 /* home: top stories */
 const tops=document.createElement('section');tops.className='band tops';
 const topList=(NEWS.filter(n=>n.top).length?NEWS.filter(n=>n.top):NEWS).slice(0,5);
 tops.innerHTML=topList.length?'<div class="in panel"><div class="th"><h2>Top stories</h2><a href="#news">All news →</a></div><div class="tlist">'+topList.map(n=>'<a class="tli" href="'+esc(n.u)+'" target="_blank" rel="noopener"><span>'+esc(RN[n.r]||"")+' · '+esc(SN[n.sec]||"")+'</span><b>'+esc(n.h)+'</b><span>'+esc(n.src||"")+' · '+esc(ago(n.t))+'</span></a>').join("")+'</div></div>':'';
 if(topList.length){const st=V.home.querySelector('header.strip');st.after(tops);}
 window.addEventListener('hashchange',()=>{if((location.hash||"").startsWith('#news')){readNewsHash();drawNews();}});
 readNewsHash();drawNews();
 /* news:v2 — region & sector filters in the sidebar */
 const nnav=document.createElement('div');nnav.className='nsub nnews';nnav.id='nnews';
 const newsLink=app.querySelector('.sidenav [data-nav="news"]');newsLink.after(nnav);
 const NOPEN={r:true,s:true};try{const o=JSON.parse(localStorage.getItem('ipulse-nnav')||'null');if(o)Object.assign(NOPEN,o);}catch(_){}
 function drawNewsNav(){const cnt=(r,s)=>NEWS.filter(n=>(r==="all"||n.r===r)&&(s==="all"||n.sec===s)).length;const onNews=/^#\/?news/.test(location.hash||"");
  const link=(r,s,label,c,act)=>'<a href="#news'+(r!=="all"||s!=="all"?'/'+r+(s!=="all"?'/'+s:''):'')+'" aria-current="'+(onNews&&act)+'" class="'+(c?'':'zero')+'">'+esc(label)+'<span class="v">'+c+'</span></a>';
  nnav.innerHTML='<button type="button" class="ngh" data-ng="r" aria-expanded="'+NOPEN.r+'">Regions</button><div class="ngl"'+(NOPEN.r?'':' hidden')+'>'+REG.map(([k,l])=>link(k,NS.s,l,cnt(k,NS.s),NS.r===k)).join("")+'</div>'+
   '<button type="button" class="ngh" data-ng="s" aria-expanded="'+NOPEN.s+'">Sectors</button><div class="ngl"'+(NOPEN.s?'':' hidden')+'>'+SEC.map(([k,l])=>link(NS.r,k,l,cnt(NS.r,k),NS.s===k)).join("")+'</div>';
  const eb=newsView.querySelector('.vband .eyebrow');if(eb)eb.textContent=(NS.r==="all"&&NS.s==="all")?'Global · by region and sector':[NS.r!=="all"?RN[NS.r]:'',NS.s!=="all"?SN[NS.s]:''].filter(Boolean).join(' · ');
  const nc=document.getElementById('ncount');if(nc&&(NS.r!=="all"||NS.s!=="all")&&!nc.querySelector('.nclr'))nc.insertAdjacentHTML('beforeend','<button type="button" class="nclr" data-fr="all" data-fs2="all">Clear filters</button>');}
 nnav.addEventListener('click',e=>{const g=e.target.closest('[data-ng]');if(g){const k=g.dataset.ng;NOPEN[k]=!NOPEN[k];try{localStorage.setItem('ipulse-nnav',JSON.stringify(NOPEN));}catch(_){}drawNewsNav();}});
 nv.addEventListener('click',e=>{if(e.target.closest('[data-fs2]')){NS.r="all";NS.s="all";NS.n=20;setNewsHash();drawNews();}},true);
 const _drawNews=drawNews;drawNews=function(){_drawNews();drawNewsNav();};
 window.addEventListener('hashchange',()=>setTimeout(drawNewsNav,0));
 drawNewsNav();
"""


def patch(s, seed=None):
    if MARK in s:
        return s
    if "/* layout:v1 */" not in s:
        sys.exit("add_news: apply add_layout.py first")

    def rep(old, new, what):
        nonlocal s
        if s.count(old) != 1:
            sys.exit(f"add_news: expected one '{what}', found {s.count(old)}")
        s = s.replace(old, new)

    i = s.index("</style>", s.index(".tabs{"))
    s = s[:i] + CSS + s[i:]
    # sidebar + titles + icon
    rep('const items=[["home","#home","Home","home"],', 'const items=[["home","#home","Home","home"],["news","#news","News","nw"],', "sidebar items")
    rep('const TITLES={home:"Home",', 'const TITLES={home:"Home",news:"News",', "titles")
    rep("fold:'<path d=\"M15 6l-6 6 6 6\"/>'};",
        "fold:'<path d=\"M15 6l-6 6 6 6\"/>',nw:'<rect x=\"3\" y=\"4\" width=\"18\" height=\"16\" rx=\"2\"/><path d=\"M7 8h10M7 12h10M7 16h6\"/>'};", "icons")
    # phone: News replaces Explorer in the bottom bar; Explorer moves into More
    rep("""'+(hasScr?'<a href="#screener" data-nav="screener">'+svg('sc')+'Explorer</a>':'<a href="https://investpulse.uk/#screener" target="_blank" rel="noopener">'+svg('sc')+'Explorer ↗</a>')+'""",
        """<a href="#news" data-nav="news">'+svg('nw')+'News</a>""", "bottom bar")
    rep("""bb.innerHTML='<a href="#home" data-nav="home">'+svg('home')+'Home</a>""",
        """bb.innerHTML='<a href="#home" data-nav="home">'+svg('home')+'Home</a><a href="#news" data-nav="news">'+svg('nw')+'News</a>""", "bottom bar start")
    rep("""<a href="#news" data-nav="news">'+svg('nw')+'News</a><button type="button" id="bbmore\"""",
        """<button type="button" id="bbmore\"""", "bottom bar end")
    rep("""sh.innerHTML='<div class="pn"><div class="grab"></div>'+""",
        """sh.innerHTML='<div class="pn"><div class="grab"></div>'+(hasScr?'<a href="#screener">'+svg('sc')+'Market Explorer</a>':'<a href="https://investpulse.uk/#screener" target="_blank" rel="noopener">'+svg('sc')+'Market Explorer ↗</a>')+""", "more sheet")
    # routing: #news/<region>/<sector>
    rep('let v=byId[h]?"markets":h==="table"?"stocks":V[h]?h:"home";',
        'const h0=h.split("/")[0];let v=byId[h]?"markets":h==="table"?"stocks":V[h0]?h0:"home";', "route")
    rep(" /* routing */", JS + " /* routing */", "routing marker")
    if seed is not None:
        m = re.search(r'(<script id="blog-data" type="application/json">)(.*?)(</script>)', s, re.S)
        d = json.loads(m.group(2))
        if not d.get("news"):
            d["news"] = seed
            s = s[:m.start(2)] + json.dumps(d, ensure_ascii=False, indent=1).replace("</", "<\\/") + s[m.end(2):]
    return s


if __name__ == "__main__":
    p = sys.argv[1]
    seed = json.load(open(sys.argv[2], encoding="utf-8")) if len(sys.argv) > 2 else None
    src = open(p, encoding="utf-8").read()
    out = patch(src, seed)
    open(p, "w", encoding="utf-8").write(out)
