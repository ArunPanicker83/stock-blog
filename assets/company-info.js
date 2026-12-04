/* InvestPulse company info bubbles.
   Company names on the page get a small sparkle badge. Tapping one shows a small "More info" pill;
   tapping that opens five bubbles: What they do, Products, Headquarters, Market value and Price.
   Facts come from /assets/companies.json (kept up to date with the news). Prices come from the
   page's own data (home page) or /assets/company-prices.json (other pages). If a company has no
   stored facts, the missing ones are looked up on Wikipedia/Wikidata, only after the reader taps. */
(function () {
  'use strict';
  if (window.__ciLoaded) return; window.__ciLoaded = true;

  var BASE = (function () {
    var s = document.currentScript && document.currentScript.src;
    try { return s ? new URL('..', s).href : '/'; } catch (_) { return '/'; }
  })();
  var DB = null, BYID = {}, RX = null, RX2 = null, ALIAS = {}, PRICES = {}, PRICE_T = '';
  var SKIP = 'script,style,noscript,textarea,input,select,option,button,a,h1,nav,header,footer,label,code,pre,svg,iframe,dialog,[contenteditable],[data-noci],.ci-n,.ci-pop,.bbar,.brand,.scrbox,thead,th,.rcr .w';
  var LINKOK = '.ni h3,.tli,.nhl,.mrw,.rcr,[data-open],[data-ci-ok]';
  var STOCKEL = '[data-open],.mrw,.rcr,article.card,td';
  var BLOCK = 'article,li,tr,.ni,.card,p,dd,blockquote,figcaption,section';

  function esc(v) { return String(v == null ? '' : v).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function reEsc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }

  /* ---------- styles ---------- */
  var css = '' +
    '.ci-n{cursor:pointer;border-radius:4px;white-space:nowrap;-webkit-tap-highlight-color:transparent}' +
    '.ci-n:after{content:"";display:inline-block;width:.66em;height:.66em;margin-left:.12em;vertical-align:.5em;border-radius:50%;background:url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 24 24%27%3E%3Cpath fill=%27%23fff%27 d=%27M12 3.5l2.1 6.4 6.4 2.1-6.4 2.1L12 20.5l-2.1-6.4L3.5 12l6.4-2.1z%27/%3E%3C/svg%3E") center/72% no-repeat,linear-gradient(135deg,#6366f1,#14b8a6);box-shadow:0 1px 3px rgba(79,70,229,.35);transition:transform .2s}' +
    '.ci-n.ci-new:after{animation:ciGlow 1.6s ease-out 1}' +
    '.ci-n:hover:after,.ci-n:focus-visible:after,.ci-n.on:after{transform:scale(1.18) rotate(20deg)}' +
    '.ci-n:hover,.ci-n:focus-visible,.ci-n.on{background:color-mix(in srgb,var(--accent,#4f46e5) 10%,transparent);outline:none}' +
    '@keyframes ciGlow{0%{transform:scale(.4);opacity:0}45%{transform:scale(1.25) rotate(30deg);opacity:1;box-shadow:0 0 0 4px rgba(99,102,241,.25)}100%{transform:none;box-shadow:0 1px 3px rgba(79,70,229,.35)}}' +
    '.ci-pop{position:fixed;z-index:2147483000;font:14px/1.45 "Inter",system-ui,sans-serif;color:var(--ink,#0b0f1a);max-width:min(340px,calc(100vw - 20px))}' +
    '.ci-pill{position:relative;display:inline-flex;align-items:center;gap:6px;border:0;border-radius:999px;padding:7px 13px;font:600 13px/1 "Inter",system-ui,sans-serif;color:#fff;background:linear-gradient(135deg,#6366f1,#14b8a6);box-shadow:0 6px 18px rgba(15,20,50,.28);cursor:pointer;animation:ciIn .16s ease-out}' +
    '.ci-pill:after{content:"";position:absolute;left:var(--ax,24px);width:10px;height:10px;background:#3d8fb5;transform:rotate(45deg);z-index:-1}' +
    '.ci-pop.up .ci-pill:after{bottom:-4px}.ci-pop.dn .ci-pill:after{top:-4px}' +
    '.ci-card{width:min(340px,calc(100vw - 20px));background:var(--card,#fff);border:1px solid var(--line,#dfe4f0);border-radius:18px;box-shadow:0 14px 40px rgba(10,15,40,.22);padding:12px 12px 10px;animation:ciIn .18s ease-out}' +
    '.ci-hd{display:flex;align-items:center;gap:8px;margin:0 2px 9px}.ci-hd b{font:700 15.5px/1.25 "Space Grotesk","Inter",system-ui,sans-serif;flex:1}' +
    '.ci-x{border:0;background:var(--zone,#eef2ff);color:var(--muted,#4a5368);width:26px;height:26px;border-radius:50%;font-size:16px;line-height:26px;cursor:pointer;flex:none}' +
    '.ci-chips{display:flex;flex-wrap:wrap;gap:6px}' +
    '.ci-chip{border:1px solid var(--line,#dfe4f0);background:var(--zone,#eef2ff);color:var(--ink,#0b0f1a);border-radius:999px;padding:6px 11px;font:600 12.5px/1.1 "Inter",system-ui,sans-serif;cursor:pointer;opacity:0;transform:translateY(6px) scale(.9);animation:ciChip .22s ease-out forwards}' +
    '.ci-chip[aria-pressed=true]{background:var(--accent,#4f46e5);border-color:var(--accent,#4f46e5);color:var(--card,#fff)}' +
    '.ci-body{margin-top:10px;padding:10px 11px;border-radius:12px;background:var(--zone,#eef2ff);min-height:20px;animation:ciIn .15s ease-out}' +
    '.ci-card,.ci-card b,.ci-card p,.ci-card li,.ci-card ul{color:var(--ink,#0b0f1a)}.ci-card li::marker{color:var(--accent,#4f46e5)}.ci-body p{margin:0}.ci-body ul{margin:0;padding-left:18px}.ci-body li{margin:1px 0}.ci-big{font:700 18px/1.25 "Space Grotesk","Inter",system-ui,sans-serif}' +
    '.ci-sm{display:block;margin-top:5px;font-size:12px;color:var(--muted,#4a5368)}.ci-up{color:var(--up,#0a7d43);font-weight:600}.ci-down{color:var(--down,#c62828);font-weight:600}' +
    '.ci-body a{font-weight:600}.ci-body .ci-nl{list-style:none;margin:0;padding:0}.ci-nl li{padding:7px 0;border-top:1px solid var(--line,#dfe4f0)}.ci-nl li:first-child{border-top:0;padding-top:0}.ci-nl li:last-child{padding-bottom:0}.ci-nl a{color:var(--ink,#0b0f1a);text-decoration:none;font-weight:600;line-height:1.35}.ci-nl a:hover{text-decoration:underline}.ci-nl .ci-sm{margin-top:2px}' +
    '@keyframes ciIn{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}' +
    '@keyframes ciChip{to{opacity:1;transform:none}}' +
    '@media (prefers-reduced-motion:reduce){.ci-n:after{animation:none!important;transition:none}.ci-pill,.ci-card,.ci-body{animation:none}.ci-chip{animation:none;opacity:1;transform:none}}';
  var st = document.createElement('style'); st.textContent = css; (document.head || document.documentElement).appendChild(st);

  /* ---------- data ---------- */
  function slug(mid, t) { return mid + '-' + String(t).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, ''); }
  function loadPagePrices() {
    var el = document.getElementById('blog-data'); if (!el) return false;
    try {
      var d = JSON.parse(el.textContent), day = (d.days || [])[0]; if (!day) return false;
      (day.markets || []).forEach(function (m) {
        (m.stocks || []).forEach(function (s) { PRICES[m.id + ':' + s.t] = { p: s.p, pn: s.pn, c: s.c, pt: s.pt, n: s.n }; });
      });
      PRICE_T = day.label || ''; return true;
    } catch (_) { return false; }
  }
  function getJSON(u) { return fetch(u, { credentials: 'omit' }).then(function (r) { if (!r.ok) throw r.status; return r.json(); }); }

  function mk(names) {
    names = names.slice().sort(function (a, b) { return b.length - a.length; });
    try { return new RegExp('(?<![\\w&\\u00C0-\\u024F])(' + names.map(reEsc).join('|') + ')(?![\\w&\\u00C0-\\u024F])', 'g'); }
    catch (_) { return new RegExp('\\b(' + names.map(reEsc).join('|') + ')\\b', 'g'); }
  }
  function init(doc) {
    DB = doc; var names = [];
    (doc.c || []).forEach(function (e) {
      BYID[e.id] = e;
      (e.a || [e.n]).forEach(function (a) { if (a && a.length > 1 && !ALIAS[a]) { ALIAS[a] = e.id; names.push(a); } });
    });
    var names2 = names.slice();
    (doc.c || []).forEach(function (e) { (e.a2 || []).forEach(function (a) { if (!ALIAS[a]) { ALIAS[a] = e.id; names2.push(a); } }); });
    RX = mk(names); RX2 = mk(names2);
    scan(document.body); observe();
  }

  /* ---------- finding names on the page ---------- */
  var seen = new WeakMap();
  function blockOf(n) { var e = n.parentElement; if (!e) return null; return e.closest('.ni,.tli,.mrw,.rcr,article.card,li,tr') || (document.getElementById('views') ? e.closest(BLOCK) : e.closest('main')) || e; }
  function scan(root) {
    if (!RX || !root) return;
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (t) {
        if (!t.nodeValue || t.nodeValue.length < 2) return NodeFilter.FILTER_REJECT;
        var p = t.parentElement; if (!p) return NodeFilter.FILTER_REJECT;
        var sk = p.closest(SKIP);
        if (sk && !((sk.tagName === 'A' || sk.tagName === 'BUTTON') && sk.closest(LINKOK) && !sk.parentElement.closest(SKIP))) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    var list = [], t; while ((t = w.nextNode())) list.push(t);
    list.forEach(wrap);
  }
  function RX1() { return RX; }
  function wrap(t) {
    var RX = t.parentElement.closest(STOCKEL) ? RX2 : RX1();
    var s = t.nodeValue; RX.lastIndex = 0; if (!RX.test(s)) return;
    var b = blockOf(t); if (!b) return;
    var used = seen.get(b); if (!used) { used = new Set(); seen.set(b, used); }
    RX.lastIndex = 0; var m, last = 0, frag = null;
    while ((m = RX.exec(s))) {
      var id = ALIAS[m[1]]; if (!id || used.has(id)) continue;
      used.add(id);
      if (!frag) frag = document.createDocumentFragment();
      if (m.index > last) frag.appendChild(document.createTextNode(s.slice(last, m.index)));
      var sp = document.createElement('span'), txt = m[1], poss = s.slice(m.index + txt.length).match(/^['\u2019]s\b/);
      if (poss) { txt += poss[0]; RX.lastIndex += poss[0].length; }
      sp.className = 'ci-n ci-new'; sp.textContent = txt; sp.dataset.ci = id;
      sp.setAttribute('role', 'button'); sp.setAttribute('tabindex', '0');
      sp.setAttribute('aria-label', m[1] + ': more company info');
      frag.appendChild(sp); last = m.index + txt.length;
    }
    if (!frag) return;
    if (last < s.length) frag.appendChild(document.createTextNode(s.slice(last)));
    t.parentNode.replaceChild(frag, t);
  }
  var pending = new Set(), timer = 0;
  function observe() {
    var mo = new MutationObserver(function (ms) {
      ms.forEach(function (m) {
        m.addedNodes.forEach(function (n) {
          if (n.nodeType === 1 && !n.closest('.ci-pop') && !(n.classList && n.classList.contains('ci-n'))) pending.add(n);
          else if (n.nodeType === 3 && n.parentElement && !n.parentElement.closest('.ci-pop')) pending.add(n.parentElement);
        });
      });
      if (pending.size && !timer) timer = setTimeout(flush, 150);
    });
    mo.observe(document.body, { childList: true, subtree: true });
  }
  function flush() {
    timer = 0; var arr = Array.from(pending); pending.clear();
    arr.forEach(function (n) { if (n.isConnected) scan(n); });
  }

  /* ---------- formatting ---------- */
  function money(bn) {
    if (bn == null || !isFinite(bn)) return null;
    if (bn >= 1000) return '$' + (bn / 1000).toFixed(bn >= 10000 ? 1 : 2) + ' trillion';
    if (bn >= 1) return '$' + (bn >= 100 ? Math.round(bn) : bn.toFixed(1)) + ' billion';
    return '$' + Math.round(bn * 1000) + ' million';
  }
  function asofText(d) {
    var a = d || (DB && DB.asof); if (!a) return '';
    try { return new Date(a + 'T12:00:00Z').toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' }); } catch (_) { return a; }
  }
  function isPrivate(e) { return /private|not listed|owned by/i.test(e.x || ''); }
  function productsHTML(p) {
    var parts = String(p).split(/,\s*(?![^()]*\))/).map(function (x) { return x.trim(); }).filter(Boolean);
    if (parts.length < 3) return '<p>' + esc(p) + '</p>';
    return '<ul>' + parts.map(function (x) { return '<li>' + esc(x.charAt(0).toUpperCase() + x.slice(1)) + '</li>'; }).join('') + '</ul>';
  }
  function priceHTML(e) {
    var k = e.k, q = k && PRICES[k];
    if (q && q.p) {
      var c = typeof q.c === 'number' ? q.c : null;
      var ch = c == null ? '' : ' <span class="' + (c > 0 ? 'ci-up' : c < 0 ? 'ci-down' : '') + '">' + (c > 0 ? '+' : c < 0 ? '−' : '') + Math.abs(c).toFixed(2) + '%</span>';
      var tm = String(q.pt || '').split(/[;(]/)[0].trim();
      var mk = k.split(':'), page = BASE + 'stock/' + slug(mk[0], mk[1]) + '/';
      return '<p class="ci-big">' + esc(q.p) + ch + '</p>' + (tm ? '<span class="ci-sm">' + esc(tm) + '</span>' : '') +
        '<span class="ci-sm"><a href="' + esc(page) + '">Full stock page, ratings and chart →</a></span>';
    }
    if (k) return '<p>The latest price isn’t loaded yet.</p><span class="ci-sm">Check the Markets section for this stock.</span>';
    if (isPrivate(e)) return '<p>Not listed on a stock market, so there is no share price.</p>';
    if (e.x) return '<p>InvestPulse doesn’t track this share yet.</p><span class="ci-sm">Listed on ' + esc(e.x) + '</span>';
    return '<p>No share price available.</p>';
  }
  function mcapHTML(e, live) {
    if (e.k && e.mc) {
      var q = PRICES[e.k], v = e.mc;
      if (q && q.pn && e.mcPx) v = e.mc * q.pn / e.mcPx;
      return '<p class="ci-big">about ' + esc(money(v)) + '</p><span class="ci-sm">Total value of all its shares, worked out from the latest price shown on InvestPulse.</span>';
    }
    if (e.mc) return '<p class="ci-big">about ' + esc(money(e.mc)) + '</p><span class="ci-sm">Total value of all its shares, as of ' + esc(asofText(e.mcd)) + '.</span>';
    if (isPrivate(e)) return '<p>Privately owned, so it has no stock-market value.</p>';
    if (live && live.mc) return '<p class="ci-big">about ' + esc(live.mc) + '</p><span class="ci-sm">From Wikidata' + (live.mcDate ? ', ' + esc(live.mcDate) : '') + '. May be out of date.</span>';
    if (live === undefined) return '<p class="ci-sm">Looking it up…</p>';
    return '<p>Not available yet.</p>';
  }

  /* ---------- live fallback (Wikipedia / Wikidata), only after a tap ---------- */
  var liveCache = {};
  function lookup(e) {
    if (liveCache[e.id]) return liveCache[e.id];
    var title = e.wk || e.n, out = {};
    var pr = getJSON('https://en.wikipedia.org/api/rest_v1/page/summary/' + encodeURIComponent(title.replace(/ /g, '_')))
      .then(function (s) {
        if (s.extract) out.w = firstSentence(s.extract);
        if (s.description) out.desc = s.description;
        if (!s.wikibase_item) return out;
        var q = s.wikibase_item;
        return getJSON('https://www.wikidata.org/w/api.php?action=wbgetentities&ids=' + q + '&props=claims&format=json&origin=*').then(function (wd) {
          var cl = ((wd.entities || {})[q] || {}).claims || {};
          var ids = [], hq = val(cl.P159), ctry = val(cl.P17), prods = (cl.P1056 || []).slice(0, 5).map(function (c) { return idOf(c); }).filter(Boolean);
          [hq, ctry].concat(prods).forEach(function (i) { if (i && ids.indexOf(i) < 0) ids.push(i); });
          var mcs = (cl.P2226 || []).map(function (c) {
            var v = c.mainsnak && c.mainsnak.datavalue && c.mainsnak.datavalue.value, d = (c.qualifiers && c.qualifiers.P585 || [])[0];
            return v ? { amt: +v.amount, unit: v.unit, t: d && d.datavalue && d.datavalue.value.time || '' } : null;
          }).filter(Boolean).sort(function (a, b) { return a.t < b.t ? 1 : -1; });
          if (mcs[0] && /Q4917$/.test(mcs[0].unit)) { out.mc = money(mcs[0].amt / 1e9); out.mcDate = mcs[0].t.slice(1, 5); }
          if (!ids.length) return out;
          return getJSON('https://www.wikidata.org/w/api.php?action=wbgetentities&ids=' + ids.join('|') + '&props=labels&languages=en&format=json&origin=*').then(function (lb) {
            function L(i) { var x = (lb.entities || {})[i]; return x && x.labels && x.labels.en && x.labels.en.value; }
            if (hq) out.hq = [L(hq), ctry && L(ctry)].filter(Boolean).filter(function (v, i, a) { return a.indexOf(v) === i; }).join(', ');
            var pl = prods.map(L).filter(Boolean); if (pl.length) out.p = pl.join(', ');
            return out;
          });
        });
      })
      .catch(function () { return out; });
    function idOf(c) { var v = c && c.mainsnak && c.mainsnak.datavalue && c.mainsnak.datavalue.value; return v && v.id; }
    function val(arr) { return arr && arr[0] ? idOf(arr[0]) : null; }
    liveCache[e.id] = pr; return pr;
  }
  function firstSentence(x) {
    var re = /[.!?]\s+(?=[A-Z0-9])/g, m;
    while ((m = re.exec(x))) {
      var before = x.slice(0, m.index).split(/\s/).pop();
      if (/^(Inc|Ltd|Co|Corp|Bros|plc|St|Dr|Mr|Mrs|Jr|Sr|No|U\.S|S\.A|N\.V|A\.G|e\.g|i\.e)$/i.test(before) || before.length < 2) continue;
      return x.slice(0, m.index + 1);
    }
    return x;
  }
  function needsLive(e) { return !e.w || !e.p || !e.hq || (!e.mc && !e.k && !isPrivate(e)); }

  /* ---------- in the news ---------- */
  var NEWS = null, newsP = null;
  function loadNews() {
    if (!newsP) newsP = getJSON(BASE + 'assets/company-news.json?t=' + Math.floor(Date.now() / 6e5)).then(function (d) { NEWS = d || {}; }).catch(function () { NEWS = {}; });
    return newsP;
  }
  function ago(t) {
    var d = Date.parse(t); if (!d) return '';
    var h = Math.round((Date.now() - d) / 36e5);
    if (h < 1) return 'just now'; if (h < 24) return h + ' h ago';
    var n = Math.round(h / 24); return n === 1 ? 'yesterday' : n + ' days ago';
  }
  function newsHTML(e) {
    if (!NEWS) return '<p class="ci-sm">Loading stories…</p>';
    var here = location.pathname, list = (NEWS[e.id] || []).filter(function (n) { return here.indexOf('/news/' + n[0] + '/') < 0; }).slice(0, 3);
    if (!list.length) return '<p>No InvestPulse stories about ' + esc(e.n) + ' in the last two weeks.</p>';
    return '<ul class="ci-nl">' + list.map(function (n) {
      return '<li><a href="' + esc(BASE + 'news/' + n[0] + '/') + '">' + esc(n[1]) + '</a><span class="ci-sm">' + esc(ago(n[2])) + '</span></li>';
    }).join('') + '</ul>';
  }

  /* ---------- the bubbles ---------- */
  var pop = null, anchor = null, ent = null, live = null, tab = null;
  var TABS = [['w', 'What they do'], ['p', 'Products'], ['hq', 'Headquarters'], ['mc', 'Market value'], ['px', 'Price'], ['nw', 'In the news']];
  function close() {
    if (pop) pop.remove(); pop = null;
    if (anchor) anchor.classList.remove('on'); anchor = null; ent = null; tab = null;
  }
  function place() {
    if (!pop || !anchor) return;
    if (!anchor.isConnected) { close(); return; }
    var r = anchor.getBoundingClientRect(), pw = pop.offsetWidth, ph = pop.offsetHeight, vw = document.documentElement.clientWidth, vh = window.innerHeight;
    if (r.bottom < 0 || r.top > vh) { close(); return; }
    var left = Math.max(10, Math.min(vw - pw - 10, r.left + r.width / 2 - 26));
    var up = r.top - ph - 10 > 8 || r.bottom + ph + 10 > vh;
    var top = up ? r.top - ph - 10 : r.bottom + 10;
    if (top < 8) top = 8;
    pop.style.left = left + 'px'; pop.style.top = top + 'px';
    pop.classList.toggle('up', up); pop.classList.toggle('dn', !up);
    pop.style.setProperty('--ax', Math.max(14, Math.min(pw - 24, r.left + r.width / 2 - left - 5)) + 'px');
  }
  function openPill(el) {
    close(); var e = BYID[el.dataset.ci]; if (!e) return;
    anchor = el; ent = e; el.classList.add('on');
    pop = document.createElement('div'); pop.className = 'ci-pop'; pop.setAttribute('role', 'dialog'); pop.setAttribute('aria-label', 'About ' + e.n);
    pop.innerHTML = '<button type="button" class="ci-pill" aria-expanded="false"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/></svg>More info</button>';
    document.body.appendChild(pop); place();
    pop.querySelector('.ci-pill').addEventListener('click', openCard);
    pop.querySelector('.ci-pill').focus({ preventScroll: true });
  }
  function openCard() {
    if (!pop || !ent) return; var e = ent;
    var priv = isPrivate(e);
    pop.innerHTML = '<div class="ci-card"><div class="ci-hd"><b>' + esc(e.n) + '</b><button type="button" class="ci-x" aria-label="Close">×</button></div>' +
      '<div class="ci-chips" role="group" aria-label="Company facts">' + TABS.map(function (t, i) {
        return '<button type="button" class="ci-chip" data-t="' + t[0] + '" aria-pressed="false" style="animation-delay:' + (i * 45) + 'ms">' + t[1] + '</button>';
      }).join('') + '</div><div class="ci-body" hidden></div></div>';
    place();
    pop.querySelector('.ci-x').addEventListener('click', close);
    pop.querySelectorAll('.ci-chip').forEach(function (b) { b.addEventListener('click', function () { show(b.dataset.t); }); });
    live = null;
    if (!NEWS) loadNews().then(function () { if (ent === e && tab === 'nw') show('nw', true); });
    if (needsLive(e)) lookup(e).then(function (o) { if (ent === e) { live = o; if (tab) show(tab, true); } });
  }
  function show(t, keep) {
    if (!pop || !ent) return; var e = ent; tab = t;
    pop.querySelectorAll('.ci-chip').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.t === t)); });
    var body = pop.querySelector('.ci-body'), h = '';
    var lv = needsLive(e) ? (live || undefined) : null, wait = '<p class="ci-sm">Looking it up…</p>', none = '<p>Not available yet.</p>';
    function from(field) { return e[field] || (lv && lv[field]) || null; }
    if (t === 'w') { var w = from('w'); h = w ? '<p>' + esc(w) + '</p>' : (lv === undefined ? wait : none); }
    else if (t === 'p') { var p = from('p'); h = p ? productsHTML(p) : (lv === undefined ? wait : none); }
    else if (t === 'hq') { var q = from('hq'); h = q ? '<p class="ci-big">' + esc(q) + '</p>' : (lv === undefined ? wait : none); }
    else if (t === 'mc') h = mcapHTML(e, lv);
    else if (t === 'px') h = priceHTML(e);
    else if (t === 'nw') h = newsHTML(e);
    if (lv && !e[t] && t !== 'px' && t !== 'mc' && lv[t]) h += '<span class="ci-sm">Source: Wikipedia / Wikidata</span>';
    body.hidden = false; body.innerHTML = h; if (!keep) body.style.animation = 'none', body.offsetHeight, body.style.animation = '';
    place();
  }

  /* events: capture phase so taps on a name don't also open links or expand cards */
  function onTap(ev) {
    var n = ev.target.closest && ev.target.closest('.ci-n');
    if (n) { ev.preventDefault(); ev.stopPropagation(); if (anchor === n) close(); else openPill(n); return; }
    if (pop && !pop.contains(ev.target)) close();
  }
  window.addEventListener('click', onTap, true);
  window.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && pop) { var a = anchor; close(); if (a) a.focus(); }
    if ((ev.key === 'Enter' || ev.key === ' ') && ev.target.classList && ev.target.classList.contains('ci-n')) { ev.preventDefault(); openPill(ev.target); }
  }, true);
  var raf = 0;
  function onMove() { if (pop && !raf) raf = requestAnimationFrame(function () { raf = 0; place(); }); }
  window.addEventListener('scroll', onMove, true); window.addEventListener('resize', onMove);
  window.addEventListener('hashchange', close);

  /* ---------- start ---------- */
  function start() {
    var onHome = loadPagePrices();
    var jobs = [getJSON(BASE + 'assets/companies.json')];
    if (!onHome) jobs.push(getJSON(BASE + 'assets/company-prices.json').then(function (p) { PRICES = p.s || {}; PRICE_T = p.t || ''; }).catch(function () {}));
    Promise.all(jobs).then(function (r) { init(r[0]); }).catch(function () {});
  }
  var go = function () { (window.requestIdleCallback || function (f) { setTimeout(f, 300); })(start, { timeout: 2000 }); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
