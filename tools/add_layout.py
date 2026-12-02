#!/usr/bin/env python3
"""App-style layout for the Daily Stock Market Blog page (idempotent).

Laptop: fixed left sidebar (collapsible to icons). Phone: slim top bar plus a
bottom tab bar (Home, Markets, Stocks, Watchlist, More). One section is shown
at a time, chosen by the web address (#home, #us/#uk/#in, #stocks, #screener,
#watchlist, #archive, #about). Home gets "Today in brief" for all markets and
"Top movers". Long card lists show 12 at a time (6 on phones); on phones rating groups
start collapsed; the table shows fewer columns on phones.
Needs add_features.py and add_table.py applied first.

Usage: python3 tools/add_layout.py <page.html>   (edits in place)
"""
import sys

MARK = "/* layout:v1 */"

CSS = MARK + r"""
.app{display:grid;grid-template-columns:248px minmax(0,1fr);min-height:100vh}
.app.mini{grid-template-columns:72px minmax(0,1fr)}
.sidenav{position:sticky;top:0;height:100vh;overflow-y:auto;display:flex;flex-direction:column;gap:4px;padding:18px 12px;color:#dbe3ff;
 background:radial-gradient(80% 40% at 0% 0%,rgba(99,102,241,.35),transparent 70%),linear-gradient(180deg,#0b1022,#0d1430 60%,#0a1226);border-right:1px solid rgba(255,255,255,.06);z-index:12}
.sidenav .brand{display:flex;align-items:center;gap:10px;font:700 20px var(--fd);color:#fff;text-decoration:none;padding:6px 10px 16px;letter-spacing:-.01em;white-space:nowrap}
.sidenav .brand i{flex:none;width:30px;height:30px;border-radius:8px;background:linear-gradient(135deg,#312e81,#0d1430);display:grid;place-items:center;border:1px solid rgba(255,255,255,.15)}
.nv{display:flex;align-items:center;gap:12px;color:#c7d2fe;text-decoration:none;font:600 15px var(--ft);padding:10px 12px;border-radius:10px;white-space:nowrap;min-height:42px}
.nv svg{flex:none;width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.nv:hover{background:rgba(255,255,255,.07);color:#fff}
.nv[aria-current=page]{background:linear-gradient(90deg,rgba(99,102,241,.45),rgba(20,184,166,.18));color:#fff;box-shadow:inset 3px 0 0 #818cf8}
.nsub{display:grid;gap:2px;margin:2px 0 6px 22px;padding-left:12px;border-left:1px solid rgba(255,255,255,.12)}
.nsub a{display:flex;align-items:center;gap:8px;color:#c7d2fe;text-decoration:none;font:500 14px var(--ft);padding:7px 10px;border-radius:8px}
.nsub a:hover{background:rgba(255,255,255,.07);color:#fff}
.nsub a[aria-current=page]{background:rgba(255,255,255,.12);color:#fff;font-weight:700}
.nsub .v{margin-left:auto;font-weight:700;font-variant-numeric:tabular-nums}.nsub .v.up{color:#45d98d}.nsub .v.down{color:#ff8a8a}
.nsub .dot{background:#5b6480}.nsub .dot.live{background:#45d98d}
.sidenav .grow{flex:1}
.sidenav .fold{all:unset;cursor:pointer;display:flex;align-items:center;gap:12px;color:#9aa4bb;font:600 14px var(--ft);padding:10px 12px;border-radius:10px}
.sidenav .fold:hover{background:rgba(255,255,255,.07);color:#fff}.sidenav .fold svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2}
.app.mini .sidenav .lbl,.app.mini .nsub,.app.mini .brand b{display:none}.app.mini .nv,.app.mini .fold{justify-content:center;padding:10px}.app.mini .fold svg{transform:scaleX(-1)}
.appcol{min-width:0;display:flex;flex-direction:column}
.topbar{position:sticky;top:0;z-index:11;display:flex;align-items:center;gap:14px;min-height:60px;padding:8px max(3vw,16px);background:color-mix(in srgb,var(--bg) 92%,transparent);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.topbar .ttl{font:600 18px var(--fd);letter-spacing:-.01em;white-space:nowrap}
.topbar .tbrand{display:none;font:700 18px var(--fd);color:var(--ink);text-decoration:none}
.topbar .find{max-width:440px;margin-left:auto}
.topbar .fbox{box-shadow:0 0 0 1px var(--line);background:var(--card)}.topbar .fbox input{color:var(--ink)}.topbar .fbox select{background:var(--zone);color:var(--ink)}
.topbar .sbtn{display:none}
.view[hidden]{display:none!important}
.tabs{position:static;box-shadow:none}
.fineprint{margin:28px max(5vw,16px) 0;padding:16px 0 28px;border-top:1px solid var(--line);font-size:13px;color:var(--muted)}
.fineprint b{color:var(--ink)}
.homex{padding-block:24px 8px}
.hgrid{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:20px}
.bcols{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.bcol h3{display:flex;align-items:center;gap:8px;font:600 17px var(--fd);margin:0 0 4px}
.bcol h3 .pc{margin-left:auto;font-size:15px}
.bcol .stat{margin-top:4px;font-size:13px;padding:3px 10px}
.bcol .bl li{font-size:15px}
.bcol .more{display:inline-block;margin-top:10px;font-weight:600;font-size:14px;text-decoration:none}
.mv h3{font:600 14px var(--ft);text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:14px 0 6px}
.mv h3:first-of-type{margin-top:0}
.mrw{all:unset;box-sizing:border-box;cursor:pointer;display:grid;grid-template-columns:minmax(0,1fr) auto auto;gap:10px;align-items:center;width:100%;padding:8px 6px;border-bottom:1px solid var(--line);border-radius:6px}
.mrw:hover{background:var(--zone)}.mrw:focus-visible{outline:2px solid var(--accent)}
.mrw b{display:block;font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.mrw span.s{font-size:13px;color:var(--muted)}
.mv .cap{font-size:13px;color:var(--muted);margin:10px 0 0}
.vhead{padding-block:26px 0}.vhead h2{font:600 clamp(26px,3.6vw,34px)/1.1 var(--fd);letter-spacing:-.02em;margin:0}.vhead p{margin:6px 0 0;color:var(--muted)}
.wlv{padding-block:8px 24px}
.lane.closed .grid,.lane.closed .showmore{display:none}
.lane h3.tg{cursor:pointer;user-select:none}.lane h3.tg::after{content:"▾";margin-left:auto;color:var(--muted);font-size:14px;transition:transform .15s}.lane.closed h3.tg::after{transform:rotate(-90deg)}
.card.mh{display:none}
.showmore{display:block;margin:14px auto 0;font:600 15px var(--ft);color:var(--accent);background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 18px;cursor:pointer}
.showmore:hover{border-color:var(--accent)}
.totop{position:fixed;right:18px;bottom:22px;z-index:30;width:46px;height:46px;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--ink);font-size:20px;cursor:pointer;box-shadow:0 8px 20px -10px rgba(0,0,0,.45);display:none}
.totop.on{display:block}
.bbar{display:none}
.sheet{position:fixed;inset:0;z-index:50;background:rgba(8,12,30,.5);display:flex;align-items:flex-end}
.sheet[hidden]{display:none}
.sheet .pn{width:100%;background:var(--bg);border-radius:18px 18px 0 0;padding:10px 14px calc(18px + env(safe-area-inset-bottom,0px));box-shadow:0 -12px 30px rgba(0,0,0,.3)}
.sheet .grab{width:44px;height:5px;border-radius:3px;background:var(--line);margin:4px auto 10px}
.sheet a{display:flex;align-items:center;gap:14px;padding:14px 10px;color:var(--ink);text-decoration:none;font:600 16px var(--ft);border-bottom:1px solid var(--line)}
.sheet a svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round;color:var(--accent)}
.ftog{display:none}
/* layout:v2 dark header on every section */
.topbar{position:sticky;isolation:isolate;overflow:visible;color:#fff;border-bottom:0;-webkit-backdrop-filter:none;backdrop-filter:none;
 background:radial-gradient(60% 160% at 0% 0%,rgba(99,102,241,.55),transparent 60%),radial-gradient(50% 160% at 100% 0%,rgba(20,184,166,.40),transparent 60%),linear-gradient(135deg,#070a17 0%,#0d1430 55%,#0a1226 100%)}
.topbar::before{content:"";position:absolute;inset:0;z-index:-1;pointer-events:none;background-image:linear-gradient(rgba(255,255,255,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.05) 1px,transparent 1px);background-size:44px 44px}
.topbar::after{content:"";position:absolute;left:0;right:0;bottom:0;height:2px;background:linear-gradient(90deg,#6366f1,#14b8a6,#a855f7);opacity:.85;pointer-events:none}
.topbar .ttl{color:#fff;background:linear-gradient(92deg,#fff 0%,#e0e7ff 45%,#99f6e4 100%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
.topbar .tbrand{color:#fff}
.topbar .fbox{background:rgba(255,255,255,.96);box-shadow:0 0 0 1px rgba(255,255,255,.25),0 10px 30px -10px rgba(0,0,0,.6)}
.topbar .fbox input{color:#0b0f1a}.topbar .fbox select{background:#eef2ff;color:#0b0f1a}
.topbar .sbtn{background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.2);color:#fff}
.view[data-view=home] .strip{border-top:1px solid rgba(255,255,255,.06)}
.dataline{font-size:13px;color:#b9c2dc;margin:-4px 0 10px}
/* stock search removed from the top bar */
.topbar .find,.topbar .sbtn{display:none!important}
/* watchlist switched off for now */
.star,#seg button[data-c="watch"]{display:none!important}
.vband{padding-top:30px;padding-bottom:30px}
.vband .in{display:block}
.vband h1{font-size:clamp(28px,4vw,42px)}
.vband p{margin-top:8px}
.view[data-view=stocks] .th1 h2,.view[data-view=screener] #scrT,.view[data-view=screener] .scr>.sub,.view[data-view=watchlist] .vhead,.view[data-view=archive] .arch>h2,.view[data-view=archive] .arch>.sub,.view[data-view=markets] .mhead h2{display:none}
.view[data-view=archive] .arch{border-top:0;margin-top:0;padding-top:20px}.view[data-view=screener] .scr{border-top:0;margin-top:0;padding-top:20px}
.view[data-view=markets] .mhead .stat{margin-top:0}
@media(max-width:900px){.topbar button.sbtn{background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.2);color:#fff}.vband{padding-top:18px;padding-bottom:18px}.vband h1{font-size:28px}}
@media(max-width:1100px){.hgrid{grid-template-columns:minmax(0,1fr)}}
@media(max-width:900px){
 .app,.app.mini{grid-template-columns:minmax(0,1fr)}
 .sidenav{display:none}
 .topbar{min-height:54px;padding:6px 14px}
 .topbar .tbrand{display:block}.topbar .ttl{display:none}
 .topbar .find{display:none;position:absolute;left:10px;right:10px;top:6px;max-width:none}
 .topbar.srch .find{display:block}.topbar.srch .tbrand,.topbar.srch .sbtn{visibility:hidden}
 .topbar .sbtn{display:grid;place-items:center;margin-left:auto;width:42px;height:42px;border-radius:10px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
 .topbar .sbtn svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2.2}
 .bbar{display:grid;grid-template-columns:repeat(5,1fr);position:fixed;left:0;right:0;bottom:0;z-index:40;background:color-mix(in srgb,var(--bg) 94%,transparent);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-top:1px solid var(--line);padding:6px 4px calc(6px + env(safe-area-inset-bottom,0px))}
 .bbar a,.bbar button{all:unset;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:3px;padding:6px 0;font:600 11px var(--ft);color:var(--muted);border-radius:10px;text-align:center}
 .bbar svg{width:23px;height:23px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
 .bbar [aria-current=page]{color:var(--accent)}.bbar [aria-current=page] svg{stroke-width:2.4}
 body{padding-bottom:calc(70px + env(safe-area-inset-bottom,0px))}
 .totop{bottom:calc(84px + env(safe-area-inset-bottom,0px));right:14px}
 .cmpbar{bottom:calc(82px + env(safe-area-inset-bottom,0px))}
 .strip p,.strip .status{display:none}.strip{padding-top:20px;padding-bottom:20px}.strip h1{font-size:30px}.strip .eyebrow{margin-bottom:8px}#dateline{margin-bottom:0;font-size:15px}
 .bcols{grid-template-columns:minmax(0,1fr);gap:22px}
 .tabhd{display:none}
}
@media(max-width:700px){
 .dt [data-k=n]{display:none}
 .dt[data-v=ov] [data-k=ex],.dt[data-v=ov] [data-k=ind],.dt[data-v=ov] [data-k=mc]{display:none}
 .ftog{display:inline-flex;align-items:center;font:600 14px var(--ft);color:var(--accent);background:transparent;border:1px solid var(--line);border-radius:8px;padding:8px 12px;min-height:40px;cursor:pointer}
 .tctl select,.tctl .rst{display:none}.tctl.open select,.tctl.open .rst{display:block}
}
"""

JS = r"""
/* layout:v1 — app shell, sections, home summary */
(function(){
 const IC={home:'<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/>',mk:'<path d="M3 17l5-6 4 4 8-9"/><path d="M14 6h6v6"/>',
  st:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M9 10v10"/>',sc:'<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4M8 11h6M11 8v6"/>',
  wl:'<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',ar:'<rect x="3" y="4" width="18" height="5" rx="1"/><path d="M5 9v10h14V9M10 13h4"/>',
  ab:'<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',mo:'<circle cx="5" cy="12" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="19" cy="12" r="1.5"/>',
  sp:'<path d="M4 4h16v16H4z"/><path d="M8 9h8M8 13h8M8 17h5"/>',fold:'<path d="M15 6l-6 6 6 6"/>'};
 const svg=k=>'<svg viewBox="0 0 24 24" aria-hidden="true">'+IC[k]+'</svg>';
 const $=s=>document.querySelector(s);
 const hasScr=!!document.getElementById('screener');const site=!!document.querySelector('.legal');
 const TITLES={home:"Home",markets:"Markets",stocks:"Rated Stocks",screener:"Market Explorer",watchlist:"Watchlist",archive:"Archive",about:"About & sources"};

 /* build the shell and move the existing sections into views */
 const app=document.createElement('div');app.className='app';
 try{if(localStorage.getItem('ipulse-mini')==='1')app.classList.add('mini');}catch(_){}
 const items=[["home","#home","Home","home"],["markets","#"+state.tab,"Markets","mk"],["stocks","#stocks","Rated Stocks","st"]]
  .concat(hasScr?[["screener","#screener","Market Explorer","sc"]]:[["ext","https://investpulse.uk/#screener","Market Explorer ↗","sc"]]).concat([["archive","#archive","Archive","ar"],["about","#about","About & sources","ab"]]);
 app.innerHTML='<aside class="sidenav" aria-label="Sections"><a class="brand" href="#home"><i>'+svg('mk').replace('aria-hidden','style="width:18px;height:18px;stroke:#5eead4" aria-hidden')+'</i><b>InvestPulse</b></a>'+
  items.map(i=>'<a class="nv" data-nav="'+i[0]+'" href="'+i[1]+'" title="'+i[2]+'"'+(/^https?:/.test(i[1])?' target="_blank" rel="noopener"':'')+'>'+svg(i[3])+'<span class="lbl">'+i[2]+'</span></a>'+(i[0]==="markets"?'<div class="nsub" id="nsub"></div>':'')).join("")+
  (site?'<a class="nv" href="stock/" title="Stock pages">'+svg('sp')+'<span class="lbl">Stock pages</span></a>':'')+'<a class="nv" href="contact/" title="Contact us">'+svg('ab')+'<span class="lbl">Contact us</span></a>'+
  '<div class="grow"></div><button type="button" class="fold" id="fold" aria-label="Collapse sidebar">'+svg('fold')+'<span class="lbl">Collapse</span></button></aside>'+
  '<div class="appcol"><header class="topbar"><a class="tbrand" href="#home">InvestPulse</a><span class="ttl" id="ttl">Home</span>'+
  '<button type="button" class="sbtn" id="sbtn" aria-label="Search">'+svg('sc').replace('<path d="M20 20l-4-4M8 11h6M11 8v6"/>','<path d="M20 20l-4-4"/>')+'</button></header><main id="views"></main>'+
  '<p class="fineprint"><b>Aggregated analyst ratings for information only — not investment advice.</b> Data may be delayed, incomplete or contain errors.</p></div>';
 const oldMain=document.querySelector('main.band'),strip=document.querySelector('header.strip'),zone=document.querySelector('section.zone');
 document.body.insertBefore(app,strip);
 const views=document.getElementById('views'),V={};
 const mkView=(id,nodes,band)=>{const v=document.createElement('div');v.className='view';v.dataset.view=id;v.hidden=true;nodes.filter(Boolean).forEach(n=>{if(band){const w=document.createElement('div');w.className='band';w.appendChild(n);v.appendChild(w);}else v.appendChild(n);});views.appendChild(v);V[id]=v;return v;};
 /* search moves to the top bar */
 const find=document.querySelector('.strip .find');if(find)app.querySelector('.topbar').appendChild(find);
 const homex=document.createElement('section');homex.className='band homex';homex.innerHTML='<div class="in hgrid"><div class="panel"><h2>Today in brief</h2><div class="bcols" id="hbrief"></div></div><div class="panel mv" id="movers"></div></div>';
 mkView('home',[strip,zone,homex]);
 mkView('markets',[document.querySelector('nav.tabs')]).appendChild((()=>{const w=document.createElement('div');w.className='band';w.appendChild(document.getElementById('market'));return w;})());
 mkView('stocks',[document.getElementById('table')]);
 if(hasScr)mkView('screener',[document.getElementById('screener')],true);
 const wlv=document.createElement('section');wlv.className='in wlv';wlv.innerHTML='<div class="vhead"><h2>Watchlist</h2><p>Stocks you starred, across all three markets. Saved in this browser only.</p></div><div id="wlcards"></div>';
 mkView('archive',[document.querySelector('section.arch')],true);
 const ft=document.querySelector('body > footer');mkView('about',[ft]);
 if(oldMain&&!oldMain.children.length)oldMain.remove();

 /* home: today in brief + top movers */
 function drawHome(){
  document.getElementById('hbrief').innerHTML=t.markets.map(m=>{const B=(m.brief&&m.brief.forTrend===m.trend)?m.brief:null;
   const mv=(B?B.moves:String(m.trend||"").split(/(?<=[.!?])\s+(?=[A-Z])/)).slice(0,3);const a=avg(m.id,t);const op=MH[m.id]&&sess(m.id,Date.now()).open;
   return '<div class="bcol"><h3>'+esc(SHORT[m.id]||m.name)+'<span class="pc num '+cls(a)+'">'+pct(a)+'</span></h3><span class="stat'+(op?' open':'')+'">'+(op?'<span class="dot live"></span>Open now':(m.closed?'Closed today':'Closed'))+'</span>'+
    '<ul class="bl">'+mv.map(x=>'<li>'+esc(x)+'</li>').join("")+'</ul><a class="more" href="#'+m.id+'">More on '+esc(SHORT[m.id]||m.name)+' →</a></div>';}).join("");
  const all=t.markets.flatMap(m=>m.stocks.filter(s=>s.c!=null&&!isNaN(s.c)).map(s=>({s,id:m.id})));
  const up=all.filter(o=>o.s.c>0).sort((a,b)=>b.s.c-a.s.c).slice(0,5),dn=all.filter(o=>o.s.c<0).sort((a,b)=>a.s.c-b.s.c).slice(0,5);
  const row=o=>'<button class="mrw" data-open="'+esc(wkey(o.id,o.s.t))+'"><span><b>'+esc(o.s.n)+'</b><span class="s">'+esc(o.s.t)+' · '+esc(EXN[o.id])+'</span></span><span class="num">'+esc(o.s.p)+'</span><span class="cg num '+cls(o.s.c)+'">'+pct(o.s.c)+'</span></button>';
  document.getElementById('movers').innerHTML='<h2>Top movers</h2><h3>Biggest gainers</h3>'+(up.length?up.map(row).join(""):'<p class="cap">No gainers yet.</p>')+'<h3>Biggest fallers</h3>'+(dn.length?dn.map(row).join(""):'<p class="cap">No fallers yet.</p>')+
   '<p class="cap">Across all covered stocks, using each card’s latest available day move. Times differ by market; tap a stock for details.</p>';}
 /* sidebar market list with live dots */
 function drawSub(){document.getElementById('nsub').innerHTML=t.markets.map(m=>{const a=avg(m.id,t);const op=MH[m.id]&&sess(m.id,Date.now()).open;
  return '<a href="#'+m.id+'" data-mk="'+m.id+'"><span class="dot'+(op?' live':'')+'"></span>'+esc(SHORT[m.id]||m.name)+'<span class="v '+cls(a)+'">'+pct(a)+'</span></a>';}).join("");}
 function drawWatch(){const xs=[...WL].map(findStock).filter(Boolean),el=document.getElementById('wlcards');
  if(!xs.length){el.innerHTML='<p class="empty" style="margin-top:18px">Nothing here yet. Tap ☆ on any stock card or table row to add it.</p>';return;}
  el.innerHTML=t.markets.map(m=>{const g=xs.filter(o=>o.id===m.id);return g.length?'<div class="lane"><h3>'+esc(EXN[m.id])+'<small>'+g.length+' stock'+(g.length>1?'s':'')+'</small></h3><div class="grid">'+g.map(o=>card(o.s,o.id)).join("")+'</div></div>':'';}).join("");hookLogos(el);}

 /* cards: 12 at a time (6 on phones); on phones rating groups start collapsed */
 const mq=window.matchMedia('(max-width:700px)');let busy=false;
 function tidy(){if(busy)return;busy=true;const root=document.getElementById('market');
  root.querySelectorAll('.lane').forEach((ln,i)=>{const g=ln.querySelector('.grid');if(!g)return;const cs=[...g.children];
   if(!ln.dataset.ly){ln.dataset.ly="1";const h=ln.querySelector('h3');if(h){h.classList.add('tg');h.setAttribute('role','button');h.tabIndex=0;h.setAttribute('aria-expanded','true');}
    if(mq.matches&&i>0){ln.classList.add('closed');h&&h.setAttribute('aria-expanded','false');}
    const N=mq.matches?6:12;if(cs.length>N){cs.slice(N).forEach(c=>c.classList.add('mh'));const b=document.createElement('button');b.type='button';b.className='showmore';b.textContent='Show '+(cs.length-N)+' more';g.after(b);}}});
  busy=false;}
 new MutationObserver(()=>{if(!busy)requestAnimationFrame(tidy);}).observe(document.getElementById('market'),{childList:true,subtree:true});
 document.getElementById('market').addEventListener('click',e=>{const sm=e.target.closest('.showmore');if(sm){sm.previousElementSibling.querySelectorAll('.mh').forEach(c=>c.classList.remove('mh'));sm.remove();return;}
  const h=e.target.closest('h3.tg');if(h){const ln=h.closest('.lane');ln.classList.toggle('closed');h.setAttribute('aria-expanded',!ln.classList.contains('closed'));}});
 document.getElementById('market').addEventListener('keydown',e=>{const h=e.target.closest('h3.tg');if(h&&(e.key==='Enter'||e.key===' ')){e.preventDefault();h.click();}});
 tidy();

 /* table: filters folded away on phones */
 const tctl=document.querySelector('.tctl');if(tctl){const fb=document.createElement('button');fb.type='button';fb.className='ftog';fb.textContent='Filters';fb.setAttribute('aria-expanded','false');
  fb.addEventListener('click',()=>{tctl.classList.toggle('open');fb.setAttribute('aria-expanded',tctl.classList.contains('open'));});tctl.insertBefore(fb,document.getElementById('tq').nextSibling);}

 /* phone: bottom tab bar + "More" sheet */
 const bb=document.createElement('nav');bb.className='bbar';bb.setAttribute('aria-label','Sections');
 bb.innerHTML='<a href="#home" data-nav="home">'+svg('home')+'Home</a><a href="#'+state.tab+'" data-nav="markets" id="bbmk">'+svg('mk')+'Markets</a><a href="#stocks" data-nav="stocks">'+svg('st')+'Rated</a>'+(hasScr?'<a href="#screener" data-nav="screener">'+svg('sc')+'Explorer</a>':'<a href="https://investpulse.uk/#screener" target="_blank" rel="noopener">'+svg('sc')+'Explorer ↗</a>')+'<button type="button" id="bbmore" data-nav="more" aria-haspopup="dialog">'+svg('mo')+'More</button>';
 document.body.appendChild(bb);
 const sh=document.createElement('div');sh.className='sheet';sh.hidden=true;sh.setAttribute('role','dialog');sh.setAttribute('aria-label','More sections');
 sh.innerHTML='<div class="pn"><div class="grab"></div>'+'<a href="#archive">'+svg('ar')+'Archive</a>'+(site?'<a href="stock/">'+svg('sp')+'Stock pages</a>':'')+'<a href="#about">'+svg('ab')+'About & sources</a>'+'<a href="contact/">'+svg('ab')+'Contact us</a></div>';
 document.body.appendChild(sh);
 document.getElementById('bbmore').addEventListener('click',()=>{sh.hidden=false;});
 sh.addEventListener('click',e=>{if(e.target===sh||e.target.closest('a'))sh.hidden=true;});
 document.addEventListener('keydown',e=>{if(e.key==='Escape')sh.hidden=true;});
 const tb=app.querySelector('.topbar');document.getElementById('sbtn').addEventListener('click',()=>{tb.classList.add('srch');const q=document.getElementById('fq');q&&q.focus();});
 const fq=document.getElementById('fq');fq&&fq.addEventListener('blur',()=>setTimeout(()=>{if(!fq.value)tb.classList.remove('srch');},200));
 document.getElementById('fold').addEventListener('click',()=>{app.classList.toggle('mini');try{localStorage.setItem('ipulse-mini',app.classList.contains('mini')?'1':'0');}catch(_){}});
 const top=document.createElement('button');top.type='button';top.className='totop';top.setAttribute('aria-label','Back to top');top.textContent='↑';document.body.appendChild(top);
 top.addEventListener('click',()=>window.scrollTo({top:0,behavior:'smooth'}));
 window.addEventListener('scroll',()=>top.classList.toggle('on',window.scrollY>900),{passive:true});

 /* routing */
 let cur=null;
 function route(){const h=(location.hash||"").replace(/^#\/?/,"");let v=byId[h]?"markets":h==="table"?"stocks":V[h]?h:"home";
  if(v!==cur){Object.entries(V).forEach(([k,el])=>el.hidden=k!==v);if(cur!==null)window.scrollTo(0,0);cur=v;}
  if(v==="markets"&&byId[h]&&state.tab!==h){state.tab=h;render();}
  document.querySelectorAll('[data-nav]').forEach(a=>{if(a.dataset.nav===v)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
  document.querySelectorAll('#nsub a').forEach(a=>{if(v==="markets"&&a.dataset.mk===state.tab)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
  document.querySelectorAll('[data-nav=markets]').forEach(a=>a.setAttribute('href','#'+state.tab));
  document.getElementById('ttl').textContent=TITLES[v]+(v==="markets"?' · '+(SHORT[state.tab]||''):'');
  if(v==="watchlist")drawWatch();sh.hidden=true;}
 window.addEventListener('hashchange',route);
 document.getElementById('tabs').addEventListener('click',()=>setTimeout(route,0));
 document.addEventListener('click',e=>{if(e.target.closest('[data-w]')&&cur==="watchlist")setTimeout(drawWatch,0);});
 drawHome();drawSub();route();setInterval(()=>{drawSub();if(cur==="home")drawHome();},60000);
})();
/* layout:v3 — live date and time on Home */
(function(){const dl=document.getElementById('dateline');if(!dl||!t)return;
 const sub=document.createElement('div');sub.className='dataline';sub.textContent='Market data from '+(t.label||t.date);dl.after(sub);
 function tick(){const n=new Date();let tz='';try{tz=new Intl.DateTimeFormat('en-GB',{timeZoneName:'short'}).formatToParts(n).find(x=>x.type==='timeZoneName').value;}catch(_){}
  dl.textContent=n.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric'})+' · '+n.toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit'})+(tz?' '+tz:'');}
 tick();setInterval(tick,15000);})();
/* layout:v2 — dark title banner on every section */
(function(){const B={stocks:["NASDAQ · LSE · NSE/BSE","Rated Stocks","Sort, filter and compare every stock with analyst coverage."],
 screener:["US · UK · India","Market Explorer","Every listed company in the US, UK and India: sector, market cap, employees, valuation and live prices. Provided by TradingView."],
 watchlist:["Your stocks","Watchlist","The stocks you starred, saved in this browser only."],
 archive:["Past days","Archive","The last 30 trading days, newest first."],
 about:["InvestPulse","About & sources","Where the data comes from, how ratings are counted, and legal notes."],
 markets:["Markets","",""]};
 const FULL={us:"NASDAQ · United States",uk:"London Stock Exchange · United Kingdom",in:"NSE & BSE · India"};
 Object.entries(B).forEach(([k,b])=>{const v=document.querySelector('.view[data-view="'+k+'"]');if(!v)return;const h=document.createElement('header');h.className='strip band vband';
  h.innerHTML='<div class="in"><div class="eyebrow">'+esc(b[0])+'</div><h1>'+esc(b[1])+'</h1><p>'+esc(b[2])+'</p></div>';v.insertBefore(h,v.firstChild);});
 const mb=document.querySelector('.view[data-view="markets"] .vband');
 function upd(){if(!mb)return;const m=byId[state.tab]||t.markets[0];mb.querySelector('.eyebrow').textContent='Markets';
  mb.querySelector('h1').textContent=SHORT[m.id]||m.name;mb.querySelector('p').textContent=(FULL[m.id]||m.name)+' · '+m.stocks.length+' stocks covered';}
 window.addEventListener('hashchange',upd);document.getElementById('tabs').addEventListener('click',()=>setTimeout(upd,0));upd();})();
"""


def patch(s):
    if MARK in s:
        return s
    for need in ("/* feat:v1 */", "/* table:v1 */"):
        if need not in s:
            sys.exit("add_layout: apply add_features.py and add_table.py first")

    def rep(old, new, what):
        nonlocal s
        if s.count(old) != 1:
            sys.exit(f"add_layout: expected one '{what}', found {s.count(old)}")
        s = s.replace(old, new)

    i = s.index("</style>", s.index(".tabs{"))
    s = s[:i] + CSS + s[i:]
    # table: column keys (for phone layout) and current view
    rep("""'<th scope="col" class="'+(c.r?'r':'')+'"'""", """'<th scope="col" data-k="'+c.k+'" class="'+(c.r?'r':'')+'"'""", "table th")
    rep("""'<td class="'+(c.r?'r':'')+'">'+c.h(o)+'</td>'""", """'<td data-k="'+c.k+'" class="'+(c.r?'r':'')+'">'+c.h(o)+'</td>'""", "table td")
    rep("host.tHead.innerHTML=", "host.dataset.v=T.v;host.tHead.innerHTML=", "table head")
    anchor = "/* feat:v1 — clicks */"
    i = s.index(anchor)
    s = s[:i] + JS + s[i:]
    return s


if __name__ == "__main__":
    p = sys.argv[1]
    src = open(p, encoding="utf-8").read()
    out = patch(src)
    open(p, "w", encoding="utf-8").write(out)
