#!/usr/bin/env python3
""""Reddit & X" pop-up (idempotent). Needs add_mobile.py applied.

Every news story and every stock pop-up gets a "Reddit & X" button. It opens a
pop-up with ready-made, live searches on Reddit (all of Reddit + the most
relevant investing subreddits) and X (latest and top posts). The search words
are pre-filled from the story or stock and can be edited. Nothing is fetched
from Reddit or X by the page itself: they are plain links, so no third-party
scripts, cookies or copied posts.

Usage: python3 tools/add_social.py <page.html>
"""
import sys

MARK = "/* social:v1 */"

CSS = MARK + r"""
.nsoc,.socb{all:unset;box-sizing:border-box;cursor:pointer;display:inline-flex;align-items:center;gap:6px;font:600 13px var(--ft);color:var(--ink);border:1px solid var(--line);border-radius:999px;padding:4px 10px;background:var(--card)}
.nsoc:hover,.socb:hover{border-color:var(--accent)}.nsoc:focus-visible,.socb:focus-visible{outline:2px solid var(--accent)}
.nsoc i,.socb i,.soh i{width:8px;height:8px;border-radius:50%;display:inline-block;flex:none}
.rdot{background:#ff4500}.xdot{background:var(--ink)}
.socb{font-size:14px;padding:8px 12px;border-radius:8px}
.ni .nsoc{margin-left:auto}.ni .nsoc+.nshare{margin-left:0}
#socdlg .db{display:grid;gap:12px}
.socq{display:flex;align-items:center;gap:8px;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:4px 4px 4px 12px}
.socq:focus-within{border-color:var(--accent)}
.socq label{font-size:13px;color:var(--muted);white-space:nowrap}
.socq input{flex:1;min-width:0;border:0;background:transparent;font:16px var(--ft);color:var(--ink);padding:8px 0;outline:none}
.socw{font-size:13.5px;line-height:1.45;border-left:4px solid var(--H);background:var(--zone);border-radius:0 8px 8px 0;padding:9px 12px;color:var(--ink)}
.soh{display:flex;align-items:center;gap:8px;font:600 16px var(--fd);margin:6px 0 0}
.sol{display:grid;gap:6px}
.sol a{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink);border:1px solid var(--line);border-radius:10px;padding:10px 12px;background:var(--card)}
.sol a:hover{border-color:var(--accent)}
.sol a span{flex:1;min-width:0}.sol a b{display:block;font-size:15px}.sol a small{display:block;font-size:13px;color:var(--muted)}
.sol a::after{content:"↗";color:var(--accent);font-weight:700}
.socn{font-size:12.5px;color:var(--muted);margin:0}
@media(max-width:700px){#socdlg{width:100vw;max-width:100vw;margin:auto 0 0;border-radius:18px 18px 0 0;max-height:88svh}.ni:not(.open) .nsoc{display:none}}
"""

JS = r"""<script>
/* social:v1 Reddit & X pop-up */
(function(){
 let D=null;const NAMES={};
 function data(){if(!D){try{D=JSON.parse(document.getElementById('blog-data').textContent);}catch(_){D={days:[],news:[]};}(D.days||[]).forEach(d=>(d.markets||[]).forEach(m=>(m.stocks||[]).forEach(s=>{const k=m.id+'|'+s.t;if(!NAMES[k])NAMES[k]=s.n;})));}return D;}
 const e=v=>String(v==null?'':v).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
 const clean=n=>String(n||'').replace(/\b(plc|inc\.?|ltd\.?|limited|corp(oration)?\.?|holdings?|group|co\.?|company|the)\b/gi,'').replace(/[(),.]/g,' ').replace(/\s+/g,' ').trim();
 const SUBM={us:['stocks','investing','wallstreetbets'],uk:['UKInvesting','investing','stocks'],in:['IndianStockMarket','IndiaInvestments','IndianStreetBets']};
 const SUBR={india:SUBM.in,americas:SUBM.us,europe:['UKInvesting','eupersonalfinance','investing'],apac:['investing','stocks','economics'],mea:['investing','economics','worldnews'],global:['economics','investing','stocks']};
 const SUBS={tech:'technology',economy:'economics',energy:'energy',finance:'finance',health:'medicine'};
 const STOP=new Set('A An The And Or Of To In On For With As At By From After Before Over Under Into Its It Is Are Be Up Down New Says Say Says Set Sets Its Their Than More Less Why How What'.split(' '));
 function newsQuery(n){const tk=(n.tk||[]).map(x=>NAMES[x[0]+'|'+x[1]]).filter(Boolean).map(clean);if(tk.length)return tk.slice(0,3).join(' OR ');
  const w=String(n.h||'').replace(/[’']s\b/g,'').split(/\s+/).map(x=>x.replace(/[^\w&-]/g,'')).filter(Boolean);
  const caps=w.filter(x=>/^[A-Z]/.test(x)&&!STOP.has(x)&&x.length>1);
  if(caps.length)return caps.slice(0,2).join(' ');
  return w.filter(x=>!STOP.has(x[0].toUpperCase()+x.slice(1))&&!/\d/.test(x)).slice(0,3).join(' ');}
 function uniq(a){return a.filter((x,i)=>x&&a.indexOf(x)===i);}
 let dlg=null,cur=null;
 function build(){dlg=document.createElement('dialog');dlg.id='socdlg';dlg.setAttribute('aria-labelledby','socT');
  dlg.innerHTML='<div class="dh"><b id="socT">What people are saying</b><button type="button" aria-label="Close" id="socX">×</button></div><div class="db">'+
   '<div class="socq"><label for="socqi">Search for</label><input id="socqi" type="search" autocomplete="off" enterkeyhint="search"></div>'+
   '<div class="socw">Posts on Reddit and X are personal opinions from the public. InvestPulse doesn’t check them, and they are not investment advice.</div>'+
   '<h4 class="soh"><i class="rdot"></i>Reddit</h4><div class="sol" id="socR"></div><h4 class="soh"><i class="xdot"></i>X</h4><div class="sol" id="socXl"></div>'+
   '<p class="socn">Links open Reddit or X in a new tab, showing the newest posts first. X may ask you to log in to see search results.</p></div>';
  document.body.appendChild(dlg);
  dlg.querySelector('#socX').addEventListener('click',()=>dlg.close());
  dlg.addEventListener('click',ev=>{if(ev.target===dlg)dlg.close();});
  dlg.querySelector('#socqi').addEventListener('input',ev=>{if(cur){cur.q=ev.target.value;draw();}});}
 function draw(){const q=(cur.q||'').trim(),enc=encodeURIComponent;
  const r=[['All of Reddit','Newest posts from the past week','https://www.reddit.com/search/?q='+enc(q)+'&sort=new&t=week']]
   .concat(cur.subs.map(s=>['r/'+s,'Newest posts in this community','https://www.reddit.com/r/'+s+'/search/?q='+enc(q)+'&restrict_sr=1&sort=new']));
  const xq=cur.x?cur.x+' OR ('+q+')':q;
  const x=[['Latest posts','Live posts as they come in','https://x.com/search?q='+enc(xq)+'&f=live'],['Top posts','The most-shared posts','https://x.com/search?q='+enc(xq)+'&f=top']];
  const row=a=>'<a href="'+e(a[2])+'" target="_blank" rel="noopener nofollow"><span><b>'+e(a[0])+'</b><small>'+e(a[1])+'</small></span></a>';
  dlg.querySelector('#socR').innerHTML=q?r.map(row).join(''):'<p class="socn">Type something to search.</p>';
  dlg.querySelector('#socXl').innerHTML=q?x.map(row).join(''):'';}
 function open(o){if(!dlg)build();cur=o;dlg.querySelector('#socT').textContent=o.title;const i=dlg.querySelector('#socqi');i.value=o.q;draw();
  try{dlg.showModal();}catch(_){dlg.setAttribute('open','');}}
 const BTN='<i class="rdot"></i><i class="xdot"></i>Reddit &amp; X';
 window.socNewsBtn=n=>'<button type="button" class="nsoc" data-socn="'+e(n.id)+'" aria-haspopup="dialog">'+BTN+'</button>';
 window.socBtn=(s,id)=>'<button type="button" class="socb" data-socs="'+e(id+'|'+s.t)+'" aria-haspopup="dialog">'+BTN+'</button>';
 document.addEventListener('click',ev=>{const b=ev.target.closest('[data-socn],[data-socs]');if(!b)return;data();ev.preventDefault();ev.stopPropagation();
  if(b.dataset.socn){const n=(data().news||[]).find(x=>String(x.id)===b.dataset.socn);if(!n)return;
   open({title:'Reddit & X on this story',q:newsQuery(n),x:'',subs:uniq((SUBR[n.r]||SUBR.global).concat(SUBS[n.sec]||[])).slice(0,4)});}
  else{const [id,t]=b.dataset.socs.split('|');const nm=clean(NAMES[id+'|'+t]||t);
   open({title:'Reddit & X on '+(NAMES[id+'|'+t]||t),q:nm,x:id==='us'?'$'+t:'',subs:SUBM[id]||SUBM.us});}},true);
})();
</script>"""


def patch(s):
    if MARK in s:
        return s
    R = [("""+'<button type="button" class="nshare" data-share="'""",
          """+(window.socNewsBtn?socNewsBtn(n):'')+'<button type="button" class="nshare" data-share="'"""),
         (""".join("")+'</div>';\n hookLogos(dlgB);""",
          """.join("")+(window.socBtn?socBtn(s,id):'')+'</div>';\n hookLogos(dlgB);""")]
    for a, b in R:
        assert s.count(a) == 1, (a[:60], s.count(a))
        s = s.replace(a, b)
    i = s.index("/* news:v2")
    s = s[:i] + CSS + s[i:]
    k = s.index("<body>") + len("<body>")
    return s[:k] + "\n" + JS + s[k:]


if __name__ == "__main__":
    p = sys.argv[1]
    out = patch(open(p, encoding="utf-8").read())
    open(p, "w", encoding="utf-8").write(out)
    print("add_social: ok")
