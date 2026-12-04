#!/usr/bin/env python3
"""Turn the Claude artifact page of the Daily Stock Market Blog into the
investpulse.uk website version.

Usage: python3 tools/build_web.py <artifact-page.html> <output index.html>

Changes made:
- Google Fonts links -> self-hosted fonts (fonts/fonts.css)
- Google favicon service -> local logos (logos/<domain>.png), initials fallback
- adds colour fallbacks for older browsers (tools/compat_css.py)
- adds the TradingView market screener (loads only after a click)
- writes per-stock pages, a stock directory, sitemap.xml and robots.txt (tools/seo_pages.py)
- adds search-engine titles, descriptions and sharing tags
- adds site favicon, canonical URL and a legal footer (Impressum, privacy, disclaimer)
The blog data and design are otherwise left exactly as they are.
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compat_css import add_fallback
from seo_pages import generate as seo_generate

SITE = "https://investpulse.uk/"

SCREENER = """<section class="in scr" id="screener" aria-labelledby="scrT">
<h2 id="scrT">Market Explorer</h2>
<p class="sub">Every listed company with sector, market cap, employees, valuation and live prices. Sort by any column. Provided by TradingView; the US view covers NASDAQ and NYSE.</p>
<div class="scrfind" role="search"><form id="scrF" autocomplete="off"><label class="vh" for="scrQ">Search any stock or company</label><div class="scrfb"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg><input id="scrQ" type="search" placeholder="Search any stock or company, e.g. Siemens or AAPL" aria-controls="scrSug" aria-autocomplete="list"><button type="submit">Search</button></div></form>
<div class="scrsug" id="scrSug" role="listbox" hidden></div>
<p class="scrhint">Type a company name or ticker from any exchange. Suggestions from our own coverage appear as you type and stay on this site. Pressing Search opens a live TradingView chart (<a href="datenschutz.html#tradingview">privacy details</a>); its own search box at the top left finds any listed company worldwide.</p></div>
<div class="scrbox scrchart" id="scrChart" hidden></div>
<div class="scrbar" role="tablist" aria-label="Market Explorer market"><button type="button" role="tab" data-mk="america" aria-selected="true">United States</button><button type="button" role="tab" data-mk="uk" aria-selected="false">United Kingdom (LSE)</button><button type="button" role="tab" data-mk="india" aria-selected="false">India (NSE/BSE)</button></div>
<div class="scrbox" id="scrBox"><div class="scrgate"><p><b>Market Explorer is provided by TradingView.</b> Loading it connects your browser to TradingView, Inc. (USA), which receives your IP address and may store cookies. Nothing is loaded until you click. <a href="datenschutz.html#tradingview">Privacy details</a></p><button type="button" class="scrgo" id="scrGo">Load Market Explorer</button></div></div>
</section>"""

SCREENER_CSS = (".scr{padding-block:36px 8px;border-top:1px solid var(--line);margin-top:28px}"
    ".scr h2{font:600 28px/1.1 var(--fd);margin:0 0 4px}"
    ".scrbar{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 12px}"
    ".scrbar button{font:600 14px var(--ft);color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:999px;padding:9px 16px;cursor:pointer;min-height:40px}"
    ".scrbar button[aria-selected=true]{background:linear-gradient(120deg,#0d1430,#312e81 70%,#134e4a 130%);color:#fff;border-color:#4f46e5}"
    ".scrbox{border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--card);min-height:220px}"
    ".scrgate{display:grid;place-items:center;gap:14px;text-align:center;padding:40px 20px;max-width:620px;margin:0 auto}"
    ".scrgate p{margin:0;color:var(--muted);font-size:15px}.scrgate b{color:var(--ink)}"
    ".scrgo{font:600 15px var(--ft);color:#fff;background:linear-gradient(90deg,#6366f1,#14b8a6);border:0;border-radius:10px;padding:12px 20px;cursor:pointer}"
    ".scrfind{position:relative;margin:16px 0 18px;max-width:720px}"
    ".scrfb{display:flex;align-items:center;gap:8px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:5px 5px 5px 14px}"
    ".scrfb:focus-within{border-color:var(--accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 25%,transparent)}"
    ".scrfb svg{flex:none;color:var(--muted)}"
    ".scrfb input{flex:1;min-width:0;border:0;background:transparent;font:16px var(--ft);color:var(--ink);padding:9px 0;outline:none}"
    ".scrfb button{font:600 15px var(--ft);color:#fff;background:linear-gradient(90deg,#6366f1,#14b8a6);border:0;border-radius:9px;padding:10px 18px;cursor:pointer}"
    ".scrhint{font-size:13px;color:var(--muted);margin:8px 2px 0}"
    ".scrsug{position:absolute;left:0;right:0;top:56px;z-index:30;background:var(--card);border:1px solid var(--line);border-radius:12px;box-shadow:0 12px 32px rgba(0,0,0,.2);padding:6px;max-height:min(60vh,420px);overflow:auto}"
    ".scrsug .h{font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);padding:8px 10px 4px}"
    ".scrsug .it{display:flex;gap:10px;align-items:center;padding:6px 8px;border-radius:8px}"
    ".scrsug .it:hover,.scrsug .it.act{background:var(--zone)}"
    ".scrsug .it button{all:unset;cursor:pointer;flex:1;min-width:0;display:flex;flex-direction:column}"
    ".scrsug .it b{font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.scrsug .it span{font-size:13px;color:var(--muted)}"
    ".scrsug .it a{font-size:13px;font-weight:600;white-space:nowrap;text-decoration:none}"
    ".scrsug .any{all:unset;box-sizing:border-box;cursor:pointer;display:block;width:100%;padding:10px;border-radius:8px;font-weight:600;color:var(--accent)}.scrsug .any:hover,.scrsug .any.act{background:var(--zone)}"
    ".scrchart{margin-bottom:18px}.scrchart .cth{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:10px 14px;border-bottom:1px solid var(--line);font-size:14px;color:var(--muted)}"
    ".scrchart .cth button{font:600 14px var(--ft);color:var(--accent);background:transparent;border:1px solid var(--line);border-radius:8px;padding:6px 12px;cursor:pointer}"
    ".scrbox .tradingview-widget-copyright{font-size:13px;padding:8px 12px;color:var(--muted)}")

SCREENER_JS = """<script>
(function(){var box=document.getElementById('scrBox'),bar=document.querySelector('.scrbar'),mk='america',on=false;
function dark(){var r=document.documentElement.getAttribute('data-theme');if(r)return r==='dark';return window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches;}
function load(){on=true;box.innerHTML='';var c=document.createElement('div');c.className='tradingview-widget-container';
 var w=document.createElement('div');w.className='tradingview-widget-container__widget';c.appendChild(w);
 var cp=document.createElement('div');cp.className='tradingview-widget-copyright';cp.innerHTML='<a href="https://www.tradingview.com/screener/" rel="noopener nofollow" target="_blank">Stock screener by TradingView</a>';c.appendChild(cp);
 var s=document.createElement('script');s.src='https://s3.tradingview.com/external-embedding/embed-widget-screener.js';s.async=true;
 s.text=JSON.stringify({width:'100%',height:640,defaultColumn:'overview',defaultScreen:'most_capitalized',market:mk,showToolbar:true,colorTheme:dark()?'dark':'light',isTransparent:true,locale:'en'});
 c.appendChild(s);box.appendChild(c);}
document.getElementById('scrGo').addEventListener('click',load);
/* search: local suggestions from our coverage; Search opens a TradingView chart with its own worldwide symbol search */
var EXP={us:'NASDAQ',uk:'LSE','in':'NSE'},EXN={us:'NASDAQ',uk:'LSE','in':'NSE/BSE'},LIST=[],seen={};
try{var D=JSON.parse(document.getElementById('blog-data').textContent);for(var i=D.days.length-1;i>=0;i--)(D.days[i].markets||[]).forEach(function(m){(m.stocks||[]).forEach(function(x){var k=m.id+':'+x.t;if(seen[k])return;seen[k]=1;LIST.push({id:m.id,t:x.t,n:x.n,ind:x.ind||''});});});}catch(_){}
var f=document.getElementById('scrF'),q=document.getElementById('scrQ'),sug=document.getElementById('scrSug'),cbox=document.getElementById('scrChart'),act=-1;
function esc(v){return String(v).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function norm(v){return String(v).toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/[^a-z0-9]+/g,' ').trim();}
function sp(o){return 'stock/'+o.id+'-'+String(o.t).toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'')+'/';}
function find(v){var n=norm(v);if(!n)return[];var r=[];LIST.forEach(function(o){var t=norm(o.t),nm=norm(o.n),sc=t===n?0:t.indexOf(n)===0?1:nm.indexOf(n)===0?2:(' '+nm).indexOf(' '+n)>=0?3:nm.indexOf(n)>=0||t.indexOf(n)>=0?4:-1;if(sc>=0)r.push([sc,o]);});
 r.sort(function(a,b){return a[0]-b[0]||a[1].n.localeCompare(b[1].n);});return r.slice(0,8).map(function(x){return x[1];});}
function drawSug(){var v=q.value.trim();act=-1;if(!v){sug.hidden=true;return;}var r=find(v),h='';
 if(r.length){h+='<div class="h">Stocks we cover</div>'+r.map(function(o,i){return '<div class="it" role="option" data-i="'+i+'"><button type="button" data-sym="'+EXP[o.id]+':'+esc(o.t)+'" data-lab="'+esc(o.n)+'"><b>'+esc(o.n)+'</b><span>'+esc(o.t)+' · '+EXN[o.id]+(o.ind?' · '+esc(o.ind):'')+'</span></button><a href="'+sp(o)+'">Stock page →</a></div>';}).join('');}
 h+='<button type="button" class="any" data-sym="" data-lab="">Search all exchanges for “'+esc(v)+'” →</button>';sug.innerHTML=h;sug.hidden=false;}
function opts(){return [].slice.call(sug.querySelectorAll('.it button,.any'));}
function chart(sym,lab){sug.hidden=true;var raw=q.value.trim();
 if(!sym){var r=find(raw),n=norm(raw);if(r.length&&(norm(r[0].t)===n||norm(r[0].n)===n)){sym=EXP[r[0].id]+':'+r[0].t;lab=r[0].n;}else{sym=raw.toUpperCase().replace(/\\s+/g,'');lab='';}}
 cbox.hidden=false;cbox.innerHTML='';var hd=document.createElement('div');hd.className='cth';
 hd.innerHTML='<span>'+(lab?'Showing <b>'+esc(lab)+'</b> ('+esc(sym)+')':'Showing “'+esc(raw)+'”. Not the company you meant? Use the chart’s own search at the top left.')+'</span><button type="button">Close</button>';
 hd.querySelector('button').addEventListener('click',function(){cbox.hidden=true;cbox.innerHTML='';});cbox.appendChild(hd);
 var c=document.createElement('div');c.className='tradingview-widget-container';c.style.height='560px';
 var w=document.createElement('div');w.className='tradingview-widget-container__widget';w.style.height='calc(100% - 32px)';c.appendChild(w);
 var cp=document.createElement('div');cp.className='tradingview-widget-copyright';cp.innerHTML='<a href="https://www.tradingview.com/" rel="noopener nofollow" target="_blank">Chart by TradingView</a>';c.appendChild(cp);
 var s=document.createElement('script');s.src='https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js';s.async=true;
 s.text=JSON.stringify({autosize:true,symbol:sym,interval:'D',timezone:'Etc/UTC',theme:dark()?'dark':'light',style:'1',locale:'en',allow_symbol_change:true,details:true,hide_side_toolbar:true,calendar:false,support_host:'https://www.tradingview.com'});
 c.appendChild(s);cbox.appendChild(c);cbox.scrollIntoView({behavior:'smooth',block:'start'});}
q.addEventListener('input',drawSug);q.addEventListener('focus',drawSug);
q.addEventListener('keydown',function(e){var o=opts();if(sug.hidden||!o.length)return;
 if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();act=(act+(e.key==='ArrowDown'?1:-1)+o.length)%o.length;o.forEach(function(x,i){(x.closest('.it')||x).classList.toggle('act',i===act);});}
 else if(e.key==='Enter'&&act>=0){e.preventDefault();o[act].click();}else if(e.key==='Escape'){sug.hidden=true;}});
sug.addEventListener('click',function(e){var b=e.target.closest('button[data-sym]');if(!b)return;chart(b.getAttribute('data-sym'),b.getAttribute('data-lab'));});
f.addEventListener('submit',function(e){e.preventDefault();if(q.value.trim())chart('','');});
document.addEventListener('click',function(e){if(!e.target.closest('.scrfind'))sug.hidden=true;});
bar.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;mk=b.getAttribute('data-mk');
 bar.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-selected',x===b?'true':'false');});if(on)load();});})();
</script>"""


INSTALL_JS = """<script>
/* Add to Home Screen: offline support + "Install the app" entry in the phone More menu */
(function(){if('serviceWorker' in navigator)window.addEventListener('load',function(){navigator.serviceWorker.register('/sw.js').catch(function(){});});
 var standalone=window.matchMedia('(display-mode: standalone)').matches||navigator.standalone;if(standalone)return;
 var ev=null,ios=/iphone|ipad|ipod/i.test(navigator.userAgent);
 window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();ev=e;});
 function add(){var pn=document.querySelector('.sheet .pn');if(!pn||pn.querySelector('.inst'))return;var a=document.createElement('a');a.href='#';a.className='inst';
  a.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="2" width="12" height="20" rx="3"/><path d="M12 7v8M8.5 11.5L12 15l3.5-3.5"/></svg>Install the app';
  a.addEventListener('click',function(e){e.preventDefault();var sh=document.querySelector('.sheet');if(ev){ev.prompt();ev=null;if(sh)sh.hidden=true;return;}
   var m=ios?'Tap the Share button in Safari, then \u201cAdd to Home Screen\u201d.':'Open your browser menu (\u22ee), then \u201cInstall app\u201d or \u201cAdd to Home screen\u201d.';
   var t=document.getElementById('toast');if(!t){t=document.createElement('div');t.id='toast';t.className='toast';document.body.appendChild(t);}
   t.textContent=m;t.classList.add('on');clearTimeout(t._h);t._h=setTimeout(function(){t.classList.remove('on');},5000);if(sh)sh.hidden=true;});
  pn.insertBefore(a,pn.querySelector('.grab').nextSibling);}
 if(document.readyState!=='loading')add();else document.addEventListener('DOMContentLoaded',add);setTimeout(add,500);})();
</script>"""


def must_replace(s, old, new, what):
    if old not in s:
        sys.exit(f"build_web: pattern not found ({what}); page structure changed")
    return s.replace(old, new, 1)


def build(src, dst):
    s = open(src, encoding="utf-8").read()

    s = must_replace(s, '<link rel="preconnect" href="https://fonts.googleapis.com">\n', "", "font preconnect")
    s = must_replace(
        s,
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap">',
        '<link rel="preload" href="fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>\n'
        '<link rel="preload" href="fonts/space-grotesk-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>\n'
        '<link rel="stylesheet" href="fonts/fonts.css">\n'
        '<link rel="icon" href="favicon.svg" type="image/svg+xml">\n'
        '<link rel="manifest" href="manifest.webmanifest">\n'
        '<link rel="alternate" type="application/rss+xml" title="InvestPulse news" href="rss.xml">\n'
        '<link rel="apple-touch-icon" href="icons/icon-180.png">\n'
        '<meta name="theme-color" content="#0b1022">\n'
        '<meta name="apple-mobile-web-app-capable" content="yes">\n'
        '<meta name="mobile-web-app-capable" content="yes">\n'
        '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
        '<meta name="apple-mobile-web-app-title" content="InvestPulse">\n'
        f'<link rel="canonical" href="{SITE}">',
        "Google Fonts stylesheet",
    )

    s = must_replace(
        s,
        'fav="https://www.google.com/s2/favicons?domain="+encodeURIComponent(s.d||"")+"&sz=128"',
        'fav="logos/"+encodeURIComponent(s.d||"")+".png"',
        "logo source",
    )

    legal_css = (
        ".legal{display:flex;flex-wrap:wrap;gap:8px 20px;align-items:center;justify-content:space-between;"
        "margin-top:28px;padding-top:18px;border-top:1px solid var(--line);font-size:14px;color:var(--muted)}"
        ".legal p{margin:0;max-width:80ch}.legal nav{display:flex;gap:16px}"
        ".legal a{font-weight:600;text-decoration:none}.legal a:hover{text-decoration:underline}\n</style>"
    )
    i = s.index("</style>", s.index(".tabs{"))
    s = s[:i] + legal_css + s[i + len("</style>"):]

    s = must_replace(
        s,
        '<footer class="band"><div class="in fgrid" id="footer"></div></footer>',
        '<footer class="band"><div class="in fgrid" id="footer"></div>'
        '<div class="in legal"><p>Data may be delayed, incomplete or contain errors. Ratings are third-party analyst '
        'opinions, collected for information only, not a recommendation to buy or sell any security.</p>'
        '<nav aria-label="Legal"><a href="news/">News archive</a><a href="stock/">Stock pages</a><a href="about/">About</a><a href="contact/">Contact us</a><a href="rss.xml">RSS feed</a><a href="impressum.html">Impressum</a><a href="datenschutz.html">Privacy</a></nav></div></footer>',
        "footer",
    )


    # search-engine basics: title, description, sharing tags (moved into <head>)
    title = "Daily Stock Market Blog: analyst ratings for NASDAQ, LSE & NSE/BSE stocks · InvestPulse"
    desc = ("Daily analyst consensus, price targets and index moves for the biggest NASDAQ, London Stock Exchange "
            "and NSE/BSE stocks, in plain English. Updated every weekday.")
    s = must_replace(s, "<title>Daily Stock Market Blog</title>\n", "", "body title")
    s = re.sub(r'<meta name="description" content="[^"]*">\n', "", s, count=1)
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": "InvestPulse", "url": SITE,
                     "description": desc})
    headtags = (f'<title>{html.escape(title)}</title>\n<meta name="description" content="{html.escape(desc)}">\n'
                f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="InvestPulse">\n'
                f'<meta property="og:title" content="{html.escape(title)}">\n<meta property="og:description" content="{html.escape(desc)}">\n'
                f'<meta property="og:url" content="{SITE}">\n<meta property="og:image" content="{SITE}og.png">\n'
                f'<meta name="twitter:card" content="summary_large_image">\n'
                f'<script type="application/ld+json">{ld}</script>\n')
    s = must_replace(s, "</head>", headtags + "</head>", "head end")
    s = s.replace("<html>", '<html lang="en">', 1)

    # links to the per-stock pages
    s = must_replace(s, "const tabs=document.getElementById('tabs');",
                     "const spath=(id,t)=>'stock/'+id+'-'+String(t).toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'')+'/';"
                     "const tabs=document.getElementById('tabs');", "tabs const")
    s = must_replace(s, """'<span class="sym">'+starBtn(o.id,o.s)+esc(o.s.t)+'</span>'""",
                     """'<span class="sym">'+starBtn(o.id,o.s)+'<a href="'+spath(o.id,o.s.t)+'">'+esc(o.s.t)+'</a></span>'""", "table symbol")
    s = must_replace(s, """card(s,id)+bigChart(s,id)+'<div class="extra">'""",
                     """card(s,id)+bigChart(s,id)+'<div class="extra"><a href="'+spath(id,s.t)+'">Full stock page →</a>'""", "dialog links")
    s = must_replace(s, "const o=e.target.closest('[data-open]');if(o){", "const o=e.target.closest('[data-open]');if(o&&!e.target.closest('a')){", "row click")
    i = s.index("</style>", s.index(".tabs{"))
    s = s[:i] + ".dt .sym a{color:inherit;text-decoration:none}.dt .sym a:hover{text-decoration:underline}" + s[i:]

    s = must_replace(s, '<section class="in arch">', SCREENER + '\n<section class="in arch">', "archive section")
    i = s.index("</style>", s.index(".tabs{"))
    s = s[:i] + SCREENER_CSS + s[i:]
    s = must_replace(s, "</body>", SCREENER_JS + "\n</body>", "body end") if "</body>" in s else s + SCREENER_JS
    s = must_replace(s, "</body>", INSTALL_JS + "\n</body>", "body end (install)") if "</body>" in s else s + INSTALL_JS
    s = add_fallback(s)
    if "assets/company-info.js" not in s:  # company info bubbles (assets/company-info.js + assets/companies.json)
        s = must_replace(s, "</body>", '<script src="/assets/company-info.js" defer></script>\n</body>', "body end (company info)")

    if "fonts.googleapis" in s or "s2/favicons" in s:
        sys.exit("build_web: a Google resource is still referenced")
    open(dst, "w", encoding="utf-8").write(s)
    n = seo_generate(s, os.path.dirname(os.path.abspath(dst)))
    print(f"build_web: index.html + {n} stock pages, sitemap.xml, robots.txt")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    build(sys.argv[1], sys.argv[2])
