#!/usr/bin/env python3
"""Split Home into separate sections (idempotent). Run BEFORE add_extras.py.

Home keeps the header, the market cards, Top stories and a "Market Pulse" teaser.
New views, listed in the sidebar (laptop) and the More sheet (phone):
  #pulse[/brief|/movers|/ratings]  Market Pulse: Today in brief, Top movers and
                                   Analyst rating changes. Laptop: one dashboard
                                   (brief on top, ratings + movers below); phone:
                                   segmented tabs. Old #brief/#top-movers/
                                   #rating-changes links redirect here.
  #currencies      Currencies & commodities (filled by add_extras.py)
  Index overview (index moves + analyst mix) stays on Home, below Market Pulse.

Usage: python3 tools/add_sections.py <page.html>
"""
import sys

MARK = "/* sections:v1 */"

SECS = [("pulse", "Market Pulse", "pl"), ("currencies", "Rates", "fx")]
PULSE_TABS = [("brief", "Today in brief"), ("movers", "Top movers"), ("ratings", "Rating changes")]

ICONS = ("pl:'<path d=\"M3 12h4l2-6 4 12 2-6h6\"/>',"
         "br:'<path d=\"M4 5h16M4 10h16M4 15h10M4 20h7\"/>',"
         "mv:'<path d=\"M7 17V7M4 10l3-3 3 3M17 7v10M14 14l3 3 3-3\"/>',"
         "rc:'<path d=\"M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z\"/>',"
         "fx:'<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M15 9.5a3 3 0 0 0-3-1.5c-1.7 0-3 .9-3 2s1.3 1.7 3 2 3 .9 3 2-1.3 2-3 2a3 3 0 0 1-3-1.5M12 6v2M12 16v2\"/>',"
         "ov:'<rect x=\"3\" y=\"3\" width=\"7\" height=\"7\" rx=\"1\"/><rect x=\"14\" y=\"3\" width=\"7\" height=\"7\" rx=\"1\"/><rect x=\"3\" y=\"14\" width=\"7\" height=\"7\" rx=\"1\"/><rect x=\"14\" y=\"14\" width=\"7\" height=\"7\" rx=\"1\"/>',")

BANNERS = ('pulse:["Brief · Movers · Rating changes","Market Pulse","Today in three views: what moved each market, the biggest movers, and analysts\' latest calls."],\n'
           ' currencies:["Currencies · Gold · Oil","Rates","Exchange rates for the rupee, euro, pound and dollar, plus gold and oil, with the change since the previous close."],\n'
           ' stocks:[')

CSS = MARK + r"""
.secv{padding-block:22px 10px}
.secv .panel>h2:first-child{display:none}
.secv #rchg .ph2,.secv #fxp .ph2{display:none}
.view[data-view=home] .zone{margin-top:18px;border-top:1px solid var(--line)}
.view[data-view=home] .zone #hours{display:none}
.view[data-view=home] .zone .panel>h2{cursor:default}
.view[data-view=home] .zone .panel>h2::after{display:none!important}
.view[data-view=home] .tlist .tli:nth-child(n+4){display:grid}
/* Market Pulse */
.pulse{padding-block:20px 10px}
.pseg{display:none}
.pgrid{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);grid-template-areas:"b b" "r m";gap:20px;align-items:start}
.pgrid>[data-p=brief]{grid-area:b}.pgrid>[data-p=movers]{grid-area:m}.pgrid>[data-p=ratings]{grid-area:r}
.view[data-view=pulse] #hbrief .bl li{display:list-item}
.view[data-view=pulse] #movers .mrw.xm{display:grid}
.view[data-view=pulse] .mvall{display:none!important}
.view[data-view=pulse] .homex .panel>h2.bh2{display:flex;align-items:center;justify-content:space-between}
.pgrid>.panel.flash{box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 35%,transparent);transition:box-shadow .3s}
.ptz{padding-block:14px 6px}
.ptz .in{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.ptc{display:grid;gap:3px;text-decoration:none;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;position:relative}
.ptc:hover{border-color:var(--accent)}
.ptc .k{display:flex;align-items:center;gap:8px;font:600 12px var(--ft);letter-spacing:.06em;text-transform:uppercase;color:var(--accent)}
.ptc .k::after{content:"→";margin-left:auto;font-size:15px}
.ptc b{font:600 16px/1.3 var(--fd)}
.ptc span.s{font-size:13px;color:var(--muted)}
.ptz h2{grid-column:1/-1;font:600 20px var(--fd);margin:4px 0 0;display:flex;align-items:center;gap:8px}
.ptz h2 small{font:500 13px var(--ft);color:var(--muted)}
@media(max-width:1100px){
 .pseg{display:flex;position:sticky;top:60px;z-index:8;gap:4px;padding:4px;margin:0 0 14px;background:var(--zone);border:1px solid var(--line);border-radius:12px}
 .pseg button{all:unset;box-sizing:border-box;flex:1;text-align:center;cursor:pointer;font:600 14px var(--ft);color:var(--muted);padding:9px 6px;border-radius:9px;white-space:nowrap}
 .pseg button[aria-selected=true]{background:var(--card);color:var(--ink);box-shadow:0 1px 4px rgba(0,0,0,.18)}
 .pseg button:focus-visible{outline:2px solid var(--accent)}
 .pgrid{display:block}.pgrid>[data-p]{display:none}.pgrid>[data-p].on{display:block}
 .view[data-view=pulse] .pgrid .panel>h2:not(.bh2),.view[data-view=pulse] #rchg .ph2 h2{display:none}
 .view[data-view=pulse] .homex .panel>h2.bh2{font-size:0;justify-content:flex-end;margin:0 0 6px}.view[data-view=pulse] .bh2 .lsn{font-size:13px}
 .view[data-view=pulse] .rcl.lim .rcr{display:grid}.view[data-view=pulse] .rcmore{display:none}
 .ptz .in{grid-template-columns:minmax(0,1fr);gap:8px}.ptc{padding:12px 14px}
}
@media(max-width:900px){.pseg{top:54px;margin-inline:-4px}.pulse .panel{padding:14px}
 .bbar{grid-template-columns:repeat(7,minmax(0,1fr));padding:5px 2px calc(5px + env(safe-area-inset-bottom,0px))}
 .bbar a,.bbar button{font-size:10.5px;gap:2px;padding:5px 0;letter-spacing:-.01em;white-space:nowrap}
 .bbar svg{width:21px;height:21px}}
@media(min-width:901px){
 .view[data-view=home] .mstrip{display:flex;gap:14px;max-width:calc(1240px + 2*max(5vw,16px));margin:0 auto;padding:22px max(5vw,16px) 0;overflow-x:auto}
 .view[data-view=home] .msc{flex:1 1 0;min-width:200px;display:grid;gap:3px;text-decoration:none;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 18px}
 .view[data-view=home] .msc:hover{border-color:var(--accent)}
 .view[data-view=home] .msc .t{display:flex;align-items:center;gap:8px;font:600 17px var(--fd)}
 .view[data-view=home] .msc .p{font:700 28px var(--fd);letter-spacing:-.01em}
 .view[data-view=home] .msc .s{font-size:13px;color:var(--muted)}
 .view[data-view=home] .msc.open{border-color:color-mix(in srgb,var(--up) 55%,var(--line))}
}
"""

JS = r"""<script>
/* sections:v1 Market Pulse tabs + Home teaser */
(function(){const P=document.querySelector('.view[data-view=pulse]');if(!P)return;
 const OLD={brief:'brief','top-movers':'movers','rating-changes':'ratings'},TABS=['brief','movers','ratings'];
 const wide=()=>window.matchMedia('(min-width:1101px)').matches;
 function sync(){const h=(location.hash||'').replace(/^#\/?/,'');if(OLD[h]){location.replace('#pulse/'+OLD[h]);return;}
  if(h.split('/')[0]!=='pulse')return;const sub=h.split('/')[1];const t=TABS.includes(sub)?sub:'brief';
  P.querySelectorAll('.pgrid>[data-p]').forEach(x=>x.classList.toggle('on',x.dataset.p===t));
  P.querySelectorAll('.pseg button').forEach(b=>b.setAttribute('aria-selected',String(b.dataset.t===t)));
  document.querySelectorAll('#psub a').forEach(a=>{if(a.dataset.t===t)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
  if(sub&&wide()){const el=P.querySelector('.pgrid>[data-p="'+t+'"]');if(el){setTimeout(()=>{el.scrollIntoView({behavior:'smooth',block:'start'});el.classList.add('flash');setTimeout(()=>el.classList.remove('flash'),1200);},60);}}}
 P.querySelector('.pseg').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;history.replaceState(null,'','#pulse/'+b.dataset.t);sync();window.scrollTo({top:0});});
 window.addEventListener('hashchange',sync);sync();
 /* Home teaser */
 let D;try{D=JSON.parse(document.getElementById('blog-data').textContent);}catch(_){return;}const t=(D.days||[])[0];if(!t)return;
 const e=v=>String(v==null?'':v).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
 const all=[];(t.markets||[]).forEach(m=>(m.stocks||[]).forEach(s=>{if(s.c!=null&&!isNaN(s.c))all.push(s);}));
 const up=all.slice().sort((a,b)=>b.c-a.c)[0],dn=all.slice().sort((a,b)=>a.c-b.c)[0];
 const pc=c=>(c>0?'+':c<0?'−':'')+Math.abs(c).toFixed(2)+'%';
 const ref=Date.parse(t.date+'T23:59:59Z')||Date.now();let rc=[];(t.markets||[]).forEach(m=>(m.stocks||[]).forEach(s=>(s.an||[]).forEach(a=>{const d=Date.parse(a[5]);if(/^(Upgrades|Downgrades|Initiates)$/.test(a[3])&&!isNaN(d)&&ref-d<=30*864e5)rc.push({s,a,d});})));
 rc.sort((x,y)=>y.d-x.d);const verb={Upgrades:'upgrades',Downgrades:'downgrades',Initiates:'starts covering'};
 const z=document.createElement('section');z.className='band ptz';
 z.innerHTML='<div class="in"><h2>Market Pulse <small>Brief · movers · rating changes</small></h2>'+
  '<a class="ptc" href="#pulse/brief"><span class="k">Today in brief</span><b>What moved NASDAQ, LSE and NSE/BSE</b><span class="s">A few plain-English lines per market</span></a>'+
  '<a class="ptc" href="#pulse/movers"><span class="k">Top movers</span>'+(up?'<b>'+e(up.n)+' <span class="'+(up.c>0?'up':'down')+'">'+pc(up.c)+'</span></b>':'<b>Biggest gainers and fallers</b>')+(dn&&dn.c<0?'<span class="s">Biggest faller: '+e(dn.n)+' '+pc(dn.c)+'</span>':'<span class="s">Biggest gainers and fallers</span>')+'</a>'+
  '<a class="ptc" href="#pulse/ratings"><span class="k">Rating changes</span><b>'+rc.length+' in the last 30 days</b><span class="s">'+(rc[0]?'Latest: '+e(rc[0].a[1])+' '+(verb[rc[0].a[3]]||'')+' '+e(rc[0].s.n):'Upgrades, downgrades and new coverage')+'</span></a></div>';
 const home=document.querySelector('.view[data-view=home]');const tops=home&&home.querySelector('.tops');if(tops)tops.after(z);else if(home)home.appendChild(z);
})();
</script>"""


def patch(s):
    if MARK in s:
        return s
    items = "".join(f',["{k}","#{k}","{t}","{i}"]' for k, t, i in SECS)
    sheet = "".join(f"<a href=\"#{k}\">'+svg('{i}')+'{t}</a>" for k, t, i in SECS)
    psub = "".join(f'<a href="#pulse/{k}" data-t="{k}">{t}</a>' for k, t in PULSE_TABS)
    seg = "".join(f'<button type="button" role="tab" data-t="{k}">{t.replace("Today in brief", "Brief").replace("Top movers", "Movers").replace("Rating changes", "Ratings")}</button>' for k, t in PULSE_TABS)
    R = [
        (" const IC={home:", " const IC={" + ICONS + "home:"),
        ('stocks:"Rated Stocks",', 'stocks:"Rated Stocks",pulse:"Market Pulse",currencies:"Rates",'),
        ('["markets","#"+state.tab,"Markets","mk"]]', '["markets","#"+state.tab,"Markets","mk"]' + items + ']'),
        ("""(i[0]==="markets"?'<div class="nsub" id="nsub"></div>':'')""",
         """(i[0]==="markets"?'<div class="nsub" id="nsub"></div>':'')+(i[0]==="pulse"?'<div class="nsub" id="psub">""" + psub + """</div>':'')"""),
        (" mkView('home',[strip,zone,homex]);",
         " mkView('home',[strip,zone]);\n"
         " const mkSec=n=>{const x=document.createElement('section');x.className='band homex secv';const w=document.createElement('div');w.className='in';w.appendChild(n);x.appendChild(w);return x;};\n"
         " const pnl=id=>{const d=document.createElement('div');d.className='panel';d.id=id;return d;};\n"
         " const pls=document.createElement('section');pls.className='band homex pulse';pls.innerHTML='<div class=\"in\"><div class=\"pseg\" role=\"tablist\" aria-label=\"Market Pulse\">" + seg.replace('"', '\\"') + "</div><div class=\"pgrid\"></div></div>';\n"
         " const pg=pls.querySelector('.pgrid');const pb=homex.querySelector('#hbrief').parentElement,pm=homex.querySelector('#movers'),pr=pnl('rchg');pb.dataset.p='brief';pm.dataset.p='movers';pr.dataset.p='ratings';pg.append(pb,pr,pm);\n"
         " mkView('pulse',[pls]);mkView('currencies',[mkSec(pnl('fxp'))]);"),
        ("""svg('mk')+'Markets</a>'+(hasScr?""",
         """svg('mk')+'Markets</a><a href="#pulse" data-nav="pulse">'+svg('pl')+'Pulse</a><a href="#currencies" data-nav="currencies">'+svg('fx')+'Rates</a>'+(hasScr?"""),
        ("""svg('sc')+'Explorer ↗</a>')+'<button""", """svg('sc')+'Explorer</a>')+'<button"""),
        ("""setInterval(()=>{drawSub();if(cur==="home")drawHome();},60000);""",
         """setInterval(()=>{drawSub();if(["home","pulse"].includes(cur))drawHome();},60000);"""),
        ("(function(){const B={stocks:[", "(function(){const B={" + BANNERS),
        ("if(window.matchMedia('(max-width:900px)').matches)p.classList.add('shut');", ""),
    ]
    for a, b in R:
        assert s.count(a) == 1, (a[:70], s.count(a))
        s = s.replace(a, b)
    i = s.index("/* news:v2")
    s = s[:i] + CSS + s[i:]
    j = s.rindex("</body>") if "</body>" in s else len(s)
    return s[:j] + JS + "\n" + s[j:]


if __name__ == "__main__":
    p = sys.argv[1]
    out = patch(open(p, encoding="utf-8").read())
    open(p, "w", encoding="utf-8").write(out)
    print("add_sections: ok")
