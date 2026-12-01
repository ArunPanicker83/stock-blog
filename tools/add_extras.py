#!/usr/bin/env python3
"""Home extras (idempotent). Needs add_layout/add_news/add_mobile applied.

- "Analyst rating changes": upgrades, downgrades and new coverage from the last
  30 days (from each stock's "an" list); tap a row to open the stock.
- "Currencies & commodities": USD/INR, EUR/INR, GBP/INR, EUR/USD, gold, Brent from
  days[i].fx (newest day that has it). Hidden when there is no fx data.
- "Listen" on Today in brief: reads the brief aloud with the phone's own voice
  (Web Speech API; nothing is sent to InvestPulse).
- Jargon helper: market terms in the brief, market pages, news summaries and stock
  pop-ups get a dotted underline; tap for a one-line plain-English explanation.

Usage: python3 tools/add_extras.py <page.html>
"""
import json
import sys

MARK = "/* extras:v1 */"

GLOSSARY = {
    "consensus": "The average view of all analysts who cover a stock, e.g. most say Buy.",
    "price target": "The share price an analyst expects in about 12 months. A forecast, not a promise.",
    "analyst": "A specialist at a bank or research firm who studies a company and rates its shares.",
    "upgrade": "An analyst raises their rating, e.g. from Hold to Buy.",
    "downgrade": "An analyst lowers their rating, e.g. from Buy to Hold.",
    "market cap": "Market value: share price × number of shares. A quick measure of a company's size.",
    "intraday": "During today's trading session, before the market closes. Figures can still change.",
    "Nasdaq-100": "The 100 largest non-financial companies listed on the Nasdaq exchange in New York.",
    "NASDAQ Composite": "An index of almost all companies listed on the Nasdaq exchange; heavy in tech.",
    "FTSE 100": "The 100 largest companies on the London Stock Exchange.",
    "FTSE 250": "The next 250 companies on the London Stock Exchange after the FTSE 100; more UK-focused.",
    "NIFTY 50": "The 50 largest companies on India's National Stock Exchange (NSE).",
    "SENSEX": "The 30 largest companies on India's Bombay Stock Exchange (BSE).",
    "index": "A basket of shares used to track a whole market, e.g. the FTSE 100.",
    "basis points": "Hundredths of a percentage point: 25 basis points = 0.25%.",
    "bond yield": "The yearly return from a bond. Rising yields usually mean higher borrowing costs.",
    "Treasury": "Bonds issued by the US government; their yields guide interest rates worldwide.",
    "inflation": "How fast prices are rising across the economy, usually measured over a year.",
    "central bank": "The bank that sets a country's interest rates, e.g. the Fed, ECB, BoE or RBI.",
    "rate cut": "A central bank lowers interest rates, making borrowing cheaper.",
    "rate hike": "A central bank raises interest rates to cool inflation.",
    "Fed": "The Federal Reserve, the US central bank.",
    "ECB": "The European Central Bank, which sets interest rates for the euro area.",
    "BoE": "The Bank of England, the UK's central bank.",
    "Bank of England": "The UK's central bank; it sets UK interest rates.",
    "RBI": "The Reserve Bank of India, India's central bank.",
    "GDP": "Gross domestic product: the total value of everything an economy produces.",
    "earnings": "A company's profit report, usually published every quarter.",
    "guidance": "A company's own forecast for its future sales or profit.",
    "dividend": "Part of a company's profit paid out to shareholders.",
    "IPO": "Initial public offering: when a company first sells shares on the stock market.",
    "ETF": "Exchange-traded fund: a fund that tracks a basket of assets and trades like a share.",
    "volatility": "How much and how fast prices swing up and down.",
    "bull market": "A long period of rising prices.",
    "bear market": "A fall of 20% or more from a recent high.",
    "rally": "A strong rise in prices over a short time.",
    "sell-off": "A sharp fall in prices as many investors sell at once.",
    "futures": "Contracts to buy or sell later at a price agreed today; often used to guess how markets will open.",
    "Brent": "The benchmark price for crude oil from the North Sea, used worldwide.",
    "OPEC+": "A group of oil-producing countries that agree how much oil to pump.",
    "rupee": "India's currency (₹).",
    "sterling": "The British pound (£).",
    "crore": "Indian unit: 1 crore = 10 million.",
    "lakh": "Indian unit: 1 lakh = 100,000.",
    "FII": "Foreign institutional investors: overseas funds buying or selling Indian shares.",
    "profit-taking": "Selling after a rise to lock in gains, which can push prices down for a while.",
    "52-week high": "The highest price in the past year.",
}

CSS = MARK + r"""
.homey{padding-block:0 8px}
.hgrid2{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:20px}
.ph2{display:flex;align-items:baseline;justify-content:space-between;gap:10px;flex-wrap:wrap}
.ph2 h2{margin:0}.ph2 small{font-size:13px;color:var(--muted)}
.rcl{display:grid;margin-top:10px}
.rcr{all:unset;box-sizing:border-box;cursor:pointer;display:grid;grid-template-columns:54px minmax(0,1fr) auto;gap:10px;align-items:center;padding:9px 6px;border-top:1px solid var(--line);border-radius:6px}
.rcr:first-child{border-top:0}.rcr:hover{background:var(--zone)}.rcr:focus-visible{outline:2px solid var(--accent)}
.rcr .d{font-size:12.5px;color:var(--muted);font-variant-numeric:tabular-nums}
.rcr b{display:block;font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rcr .w{display:block;font-size:13px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rtag{font:700 11.5px var(--ft);border-radius:999px;padding:3px 9px;white-space:nowrap}
.rtag.up{background:var(--upbg);color:var(--up)}.rtag.down{background:var(--downbg);color:var(--down)}.rtag.new{background:var(--zone);color:var(--accent);border:1px solid var(--line)}
.rcl.lim .rcr:nth-child(n+7){display:none}
.rcmore{display:block;width:100%;margin-top:10px;font:600 14px var(--ft);color:var(--accent);background:transparent;border:1px solid var(--line);border-radius:10px;padding:9px;cursor:pointer}
.fxg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:12px}
.fxi{border:1px solid var(--line);border-radius:10px;padding:10px 12px;background:var(--zone);display:grid;gap:1px}
.fxi .k{font:600 13px var(--ft);color:var(--muted)}
.fxi .v{font:700 19px var(--fd);letter-spacing:-.01em;font-variant-numeric:tabular-nums}
.fxi .c{font-size:13px;font-weight:700;font-variant-numeric:tabular-nums}
.fxn{font-size:12.5px;color:var(--muted);margin:10px 0 0}
.lsn{all:unset;box-sizing:border-box;cursor:pointer;display:inline-flex;align-items:center;gap:6px;font:600 13px var(--ft);color:var(--accent);border:1px solid var(--line);border-radius:999px;padding:5px 12px;background:var(--card)}
.lsn svg{width:15px;height:15px;fill:currentColor}
.lsn[aria-pressed=true]{background:var(--accent);color:var(--bg);border-color:var(--accent)}
.lsn:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.homex .panel>h2.bh2{display:flex;align-items:center;justify-content:space-between;gap:10px}
.jg{all:unset;cursor:help;border-bottom:1.5px dotted color-mix(in srgb,var(--accent) 70%,transparent);color:inherit}
.jg:hover,.jg:focus-visible{background:color-mix(in srgb,var(--accent) 12%,transparent);border-radius:3px}
.jgpop{position:fixed;z-index:70;max-width:min(340px,calc(100vw - 24px));background:#0d1430;color:#fff;border:1px solid #4f46e5;border-radius:12px;padding:11px 14px;box-shadow:0 16px 40px -12px rgba(8,12,30,.7);font:14px/1.45 var(--ft)}
.jgpop b{display:block;font:700 14px var(--ft);color:#a5b4fc;margin-bottom:2px;text-transform:capitalize}
@media(max-width:1100px){.hgrid2{grid-template-columns:minmax(0,1fr)}}
@media(max-width:900px){.view[data-view=home]>.homey{order:4}.homey .panel{padding:14px}.fxg{grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}.fxi{padding:8px 10px}.fxi .v{font-size:16px}.fxi .k{font-size:12px}.rcl.lim .rcr:nth-child(n+5){display:none}}
@media(max-width:420px){.fxg{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(min-width:901px){.mvall{display:none!important}}
@media(max-width:600px){.rcr{grid-template-columns:44px minmax(0,1fr) auto;gap:8px;align-items:start}.rcr .d{padding-top:2px}.rcr b{white-space:normal;font-size:14.5px}.rcr .w{white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;font-size:12.5px}.rtag{font-size:10.5px;padding:2px 7px}}
"""

JS_TMPL = r"""<script>
/* extras:v1 rating changes, currencies & commodities, listen, jargon helper */
(function(){
 let D;try{D=JSON.parse(document.getElementById('blog-data').textContent);}catch(_){return;}
 const days=D.days||[];if(!days.length)return;const t=days[0];
 const e=v=>String(v==null?'':v).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
 const EXN={us:'NASDAQ',uk:'LSE',in:'NSE/BSE'};
 let sec=null;
 if(!document.getElementById('rchg')){const homex=document.querySelector('.homex');if(!homex)return;
 const sec=document.createElement('section');sec.className='band homey';
 sec.innerHTML='<div class="in hgrid2"><div class="panel" id="rchg"></div><div class="panel" id="fxp"></div></div>';
 homex.after(sec);}
 /* rating changes */
 (function(){const ref=Date.parse(t.date+'T23:59:59Z')||Date.now();const rows=[];const seen={};
  (t.markets||[]).forEach(m=>(m.stocks||[]).forEach(s=>(s.an||[]).forEach(a=>{
   const act=String(a[3]||'');if(!/^(Upgrades|Downgrades|Initiates)$/.test(act))return;
   const dt=Date.parse(a[5]);if(isNaN(dt)||ref-dt>30*864e5||dt-ref>864e5)return;
   const k=m.id+s.t+a[1]+act+a[5];if(seen[k])return;seen[k]=1;rows.push({id:m.id,s,a,act,dt});})));
  rows.sort((x,y)=>y.dt-x.dt);
  const el=document.getElementById('rchg');
  const tag=a=>a==='Upgrades'?'<span class="rtag up">↑ Upgrade</span>':a==='Downgrades'?'<span class="rtag down">↓ Downgrade</span>':'<span class="rtag new">New coverage</span>';
  const tgt=v=>{v=String(v||'');return v&&v!=='n/a'?' · target '+v:'';};
  el.innerHTML='<div class="ph2"><h2>Analyst rating changes</h2><small>Last 30 days</small></div>'+
   (rows.length?'<div class="rcl lim" id="rcl">'+rows.map(r=>'<button type="button" class="rcr" data-open="'+e(r.id+'|'+r.s.t)+'"><span class="d">'+e(new Date(r.dt).toLocaleDateString('en-GB',{day:'numeric',month:'short',timeZone:'UTC'}))+'</span><span><b>'+e(r.s.n)+'</b><span class="w">'+e(r.a[1])+': '+e(r.a[2])+e(tgt(r.a[4]))+' · '+e(r.s.t)+' · '+e(EXN[r.id])+'</span></span>'+tag(r.act)+'</button>').join('')+'</div>'+
    (rows.length>6?'<button type="button" class="rcmore" id="rcmore">Show all '+rows.length+' changes</button>':'')
   :'<p class="fxn">No upgrades, downgrades or new coverage in the last 30 days for the stocks we follow.</p>')+
   '<p class="fxn">Changes by individual analysts at banks and research firms. Not investment advice.</p>';
  const mb=document.getElementById('rcmore');if(mb)mb.addEventListener('click',()=>{const l=document.getElementById('rcl');l.classList.toggle('lim');mb.textContent=l.classList.contains('lim')?'Show all '+rows.length+' changes':'Show fewer';});})();
 /* currencies & commodities */
 (function(){const el=document.getElementById('fxp');const d=days.find(x=>x.fx&&(x.fx.items||[]).length);
  if(!d){el.innerHTML='<div class="ph2"><h2>Rates: currencies &amp; commodities</h2></div><p class="fxn">Exchange rates, gold and oil prices will appear here after the next update.</p>';return;}
  const fx=d.fx;const pc=c=>c==null||isNaN(c)?'':(c>0?'+':c<0?'−':'')+Math.abs(c).toFixed(2)+'%';const cl=c=>c>0?'up':c<0?'down':'flat';
  el.innerHTML='<div class="ph2"><h2>Rates: currencies &amp; commodities</h2></div><div class="fxg">'+fx.items.map(i=>'<div class="fxi" title="'+e(i.l||'')+'"><span class="k">'+e(i.k)+'</span><span class="v">'+e(i.p)+'</span><span class="c '+cl(i.c)+'">'+e(pc(i.c))+'</span></div>').join('')+'</div><p class="fxn">'+e(fx.t||'')+'</p>';})();
 /* listen */
 (function(){if(!('speechSynthesis' in window))return;const p=document.getElementById('hbrief');const h=p&&p.parentElement.querySelector('h2');if(!h)return;
  h.classList.add('bh2');const b=document.createElement('button');b.type='button';b.className='lsn';b.setAttribute('aria-pressed','false');
  const PLAY='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>Listen',STOP='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7h10v10H7z"/></svg>Stop';
  b.innerHTML=PLAY;h.appendChild(b);
  function speakText(){const parts=['Today in brief, '+(document.getElementById('dateline')||{}).textContent+'.'];
   p.querySelectorAll('.bcol').forEach(c=>{const hh=c.querySelector('h3');if(hh)parts.push(hh.textContent.replace(/([+−-])(\d)/,(m,s,d)=>(s==='+'?'up ':'down ')+d).replace('%',' percent')+'.');
    c.querySelectorAll('.bl li').forEach(li=>parts.push(li.textContent));});
   return parts.join(' ').replace(/−/g,'minus ').replace(/(\d)%/g,'$1 percent').replace(/·/g,',');}
  function stop(){speechSynthesis.cancel();b.innerHTML=PLAY;b.setAttribute('aria-pressed','false');}
  b.addEventListener('click',()=>{if(speechSynthesis.speaking){stop();return;}
   const u=new SpeechSynthesisUtterance(speakText());const vs=speechSynthesis.getVoices();const v=vs.find(x=>/^en-GB/i.test(x.lang))||vs.find(x=>/^en/i.test(x.lang));if(v)u.voice=v;u.lang=v?v.lang:'en-GB';u.rate=1;
   u.onend=u.onerror=()=>{b.innerHTML=PLAY;b.setAttribute('aria-pressed','false');};speechSynthesis.speak(u);b.innerHTML=STOP;b.setAttribute('aria-pressed','true');});
  window.addEventListener('hashchange',stop);})();
 /* jargon helper */
 (function(){const G=__GLOSSARY__;const keys=Object.keys(G).sort((a,b)=>b.length-a.length);
  const esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
  const RE=new RegExp('\\b('+keys.map(k=>esc(k).replace(/\\ /g,'[\\s-]')).join('|')+')(s|es)?\\b','i');
  const lookup=w=>{w=w.toLowerCase().replace(/-/g,' ');return keys.find(k=>k.toLowerCase().replace(/-/g,' ')===w);};
  const ROOTS='#hbrief,#market .mhead,.nlist .ni>p,#dlgB .why,#dlgB .cons,#rchg .w';
  function wrap(root){if(root.dataset.jg)return;root.dataset.jg='1';const used=new Set();
   const tw=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest('a,button,.jg,input,h3 .pc')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
   const nodes=[];while(tw.nextNode())nodes.push(tw.currentNode);
   nodes.forEach(n=>{let node=n,guard=0;while(node&&guard++<6){const m=RE.exec(node.nodeValue);if(!m)break;const k=lookup(m[1]);if(!k||used.has(k)){
       /* skip this match: split after it and continue */const rest=node.splitText(m.index+m[0].length);node=rest;continue;}
     used.add(k);const mid=node.splitText(m.index);const rest=mid.splitText(m[0].length);
     const b=document.createElement('button');b.type='button';b.className='jg';b.dataset.g=k;b.textContent=mid.nodeValue;b.setAttribute('aria-label',mid.nodeValue+': what does this mean?');
     mid.replaceWith(b);node=rest;}});}
  let tm=0;function scan(){clearTimeout(tm);tm=setTimeout(()=>document.querySelectorAll(ROOTS).forEach(wrap),250);}
  new MutationObserver(scan).observe(document.body,{childList:true,subtree:true});scan();
  let pop=null;function hide(){if(pop){pop.remove();pop=null;}}
  document.addEventListener('click',ev=>{const b=ev.target.closest('.jg');if(!b){if(!ev.target.closest('.jgpop'))hide();return;}
   ev.preventDefault();ev.stopPropagation();hide();pop=document.createElement('div');pop.className='jgpop';pop.setAttribute('role','tooltip');
   pop.innerHTML='<b>'+e(b.dataset.g)+'</b>'+e(G[b.dataset.g]);document.body.appendChild(pop);
   const r=b.getBoundingClientRect(),pw=pop.offsetWidth,ph=pop.offsetHeight;let x=Math.min(Math.max(12,r.left+r.width/2-pw/2),innerWidth-pw-12),y=r.bottom+8;if(y+ph>innerHeight-90)y=r.top-ph-8;
   pop.style.left=x+'px';pop.style.top=Math.max(12,y)+'px';},true);
  document.addEventListener('keydown',ev=>{if(ev.key==='Escape')hide();});window.addEventListener('scroll',hide,{passive:true});})();
})();
</script>"""


def patch(s):
    if MARK in s:
        return s
    js = JS_TMPL.replace("__GLOSSARY__", json.dumps(GLOSSARY, ensure_ascii=False))
    i = s.index("/* news:v2")
    s = s[:i] + CSS + s[i:]
    j = s.rindex("</body>") if "</body>" in s else len(s)
    return s[:j] + js + "\n" + s[j:]


if __name__ == "__main__":
    p = sys.argv[1]
    out = patch(open(p, encoding="utf-8").read())
    open(p, "w", encoding="utf-8").write(out)
    print("add_extras: ok")
