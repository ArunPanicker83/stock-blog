#!/usr/bin/env python3
"""Search-engine pages for investpulse.uk, generated from the blog data.

Writes, next to index.html:
  stock/<exchange>-<ticker>/index.html   one page per stock (latest data, rating history)
  stock/index.html                       directory of all stock pages
  sitemap.xml, robots.txt
Stocks that dropped out of today's list keep a page built from the most
recent day they were covered, so old links never break.
Called by build_web.py; can also run alone:
  python3 tools/seo_pages.py <page.html> <site folder>
"""
import datetime
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import news_pages  # noqa: E402

SITE = "https://investpulse.uk/"
BRAND = "InvestPulse"
EXN = {"us": "NASDAQ", "uk": "LSE", "de": "XETRA", "in": "NSE/BSE"}
EXFULL = {"us": "NASDAQ (US)", "uk": "London Stock Exchange (UK)", "de": "Deutsche Börse Xetra (Germany)", "in": "NSE/BSE (India)"}
CN = {"SB": "Strong Buy", "B": "Buy", "H": "Hold", "S": "Sell"}
HL = ["1 day", "1 week", "1 month", "6 months", "1 year"]


def esc(x):
    return html.escape(str(x if x is not None else ""), quote=True)


def slug(mid, t):
    return mid + "-" + re.sub(r"[^a-z0-9]+", "-", str(t).lower()).strip("-")


def pct(v):
    if v is None:
        return "–"
    return ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):.2f}%"


def cls(v):
    return "" if v is None else ("up" if v > 0 else "down" if v < 0 else "flat")


def big(n):
    if n is None:
        return None
    for d, s in ((1e12, "T"), (1e9, "B"), (1e6, "M")):
        if n >= d:
            return f"${n / d:.2f}{s}"
    return f"${n:,.0f}"


def cons_info(s):
    c = str(s.get("cons") or "")
    n = re.search(r"(\d+)\s+analysts", c)
    m = re.search(r"avg PT\s*([^\d·]{0,3})([\d,]+(?:\.\d+)?)\s*(p\b)?", c)
    pt = (m.group(1) + m.group(2) + (m.group(3) or "")).strip() if m else None
    up = None
    if m and s.get("pn"):
        price = re.sub(r"^[≈~\s]+", "", str(s.get("p") or ""))
        cp = "p" if re.search(r"p\s*$", price) else (re.match(r"^[^\d]*", price).group(0).strip())
        ct = "p" if m.group(3) else m.group(1).strip()
        if cp == ct:
            up = (float(m.group(2).replace(",", "")) / s["pn"] - 1) * 100
    return (int(n.group(1)) if n else None), pt, up


def chart(s):
    raw = list(reversed(s.get("h") or [])) + [s.get("pn")]
    lab = ["1Y ago", "6M ago", "1M ago", "1W ago", "1D ago", "Latest"]
    pts = [(i, v) for i, v in enumerate(raw) if v is not None]
    if len(pts) < 2:
        return '<p class="muted">Not enough verified closing prices for a chart yet.</p>'
    W, H, L, R, T, B = 640, 240, 14, 14, 28, 34
    vs = [v for _, v in pts]
    lo, hi = min(vs), max(vs)
    pad = (hi - lo) * 0.12 or hi * 0.02 or 1
    y0, y1 = lo - pad, hi + pad
    X = lambda i: L + i / 5 * (W - L - R)
    Y = lambda v: T + (y1 - v) / (y1 - y0) * (H - T - B)
    up = vs[-1] >= vs[0]
    col = "#0a7d43" if up else "#c62828"
    line = " ".join(("L" if k else "M") + f"{X(i):.1f} {Y(v):.1f}" for k, (i, v) in enumerate(pts))
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Closing prices over the past year">']
    for i in range(6):
        anchor = "start" if i == 0 else "end" if i == 5 else "middle"
        out.append(f'<line x1="{X(i):.1f}" x2="{X(i):.1f}" y1="{T}" y2="{H - B}" class="gl"/>'
                   f'<text x="{X(i):.1f}" y="{H - 10}" text-anchor="{anchor}" class="ax">{lab[i]}</text>')
    out.append(f'<path d="{line} L{X(pts[-1][0]):.1f} {H - B} L{X(pts[0][0]):.1f} {H - B} Z" fill="{col}" opacity=".10"/>')
    out.append(f'<path d="{line}" fill="none" stroke="{col}" stroke-width="2.5" stroke-linejoin="round"/>')
    for i, v in pts:
        anchor = "start" if i == 0 else "end" if i == 5 else "middle"
        out.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="4" class="dot" stroke="{col}"/>'
                   f'<text x="{X(i):.1f}" y="{Y(v) - 10:.1f}" text-anchor="{anchor}" class="vl">{v:,.2f}</text>')
    out.append("</svg>")
    return "".join(out)


CSS = """@import url("../fonts/fonts.css");
:root{color-scheme:light dark;--bg:#fff;--ink:#0b0f1a;--muted:#4a5368;--line:#dfe4f0;--zone:#eef2ff;--card:#fff;--accent:#4f46e5;--up:#0a7d43;--down:#c62828;--upbg:#e2f4ea;--downbg:#fde8e8;--SB:#0a7d43;--B:#3a9b6e;--H:#a86f00;--S:#c62828}
@media(prefers-color-scheme:dark){:root{--bg:#0a0d18;--ink:#e8ecf6;--muted:#9aa4bb;--line:#232a40;--zone:#11172c;--card:#0f1426;--accent:#a5b4fc;--up:#45d98d;--down:#ff7070;--upbg:#0f2e1e;--downbg:#3a1519;--SB:#45d98d;--B:#8fd8b0;--H:#f2c14e;--S:#ff7070}}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Inter",system-ui,sans-serif}
a{color:var(--accent)}
.band{padding-left:max(5vw,16px);padding-right:max(5vw,16px)}
.in{max-width:1040px;margin:0 auto}
.top{color:#fff;padding-block:18px 22px;background:radial-gradient(60% 140% at 0% 0%,rgba(99,102,241,.55),transparent 60%),radial-gradient(50% 140% at 100% 0%,rgba(20,184,166,.4),transparent 60%),linear-gradient(135deg,#070a17,#0d1430 55%,#0a1226);border-bottom:2px solid #6366f1}
.top .in{display:flex;flex-wrap:wrap;gap:10px 24px;align-items:center;justify-content:space-between}
.brand{font:700 20px "Space Grotesk",system-ui,sans-serif;color:#fff;text-decoration:none;letter-spacing:-.01em}
.nav{display:flex;flex-wrap:wrap;gap:6px 18px}.nav a{color:#c7d2fe;text-decoration:none;font-weight:600;font-size:15px}.nav a:hover{color:#fff}
.crumbs{font-size:14px;color:var(--muted);margin:22px 0 6px}.crumbs a{color:var(--muted)}
h1{font:700 clamp(28px,4.6vw,42px)/1.1 "Space Grotesk",system-ui,sans-serif;letter-spacing:-.02em;margin:0}
h1 small{font:500 18px "Inter",system-ui,sans-serif;color:var(--muted);margin-left:8px;letter-spacing:0}
h2{font:600 22px "Space Grotesk",system-ui,sans-serif;margin:36px 0 12px}
.meta{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.tag{font-size:13px;font-weight:600;border:1px solid var(--line);border-radius:999px;padding:4px 12px;color:var(--muted);background:var(--card)}
.hero{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:20px;margin-top:22px}
.box{border:1px solid var(--line);border-radius:12px;padding:18px;background:var(--card)}
.price{font:600 38px "Space Grotesk",system-ui,sans-serif;letter-spacing:-.02em}
.chg{font-weight:700;font-size:16px;padding:3px 10px;border-radius:6px;margin-left:10px;vertical-align:middle}
.chg.up{color:var(--up);background:var(--upbg)}.chg.down{color:var(--down);background:var(--downbg)}
.up{color:var(--up)}.down{color:var(--down)}.flat,.muted{color:var(--muted)}
.small{font-size:14px;color:var(--muted)}
.rb{display:inline-block;font-size:14px;font-weight:700;color:#fff;border-radius:6px;padding:4px 10px}
.bSB{background:var(--SB)}.bB{background:var(--B)}.bH{background:var(--H)}.bS{background:var(--S)}
.kv{display:grid;grid-template-columns:auto 1fr;gap:6px 16px;margin:12px 0 0;font-size:15px}.kv dt{color:var(--muted)}.kv dd{margin:0;font-weight:600;text-align:right;font-variant-numeric:tabular-nums}
.why{font-size:17px;margin:14px 0 0}
table{width:100%;border-collapse:collapse;font-size:15px}
th,td{padding:9px 10px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}
th{font-size:13px;color:var(--muted);font-weight:600;background:var(--zone)}
td.r,th.r{text-align:right;font-variant-numeric:tabular-nums}
.scroll{overflow-x:auto;border:1px solid var(--line);border-radius:12px}
.chart svg{width:100%;height:auto;display:block}.chart .gl{stroke:var(--line);stroke-dasharray:3 4}.chart .ax{font-size:12px;fill:var(--muted)}.chart .vl{font-size:12px;font-weight:600;fill:var(--ink)}.chart .dot{fill:var(--card);stroke-width:2}
.links{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}.links a{font-weight:600;font-size:14px;text-decoration:none;border:1px solid var(--line);border-radius:8px;padding:8px 12px}
.rel{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,220px),1fr));gap:10px}
.rel a{display:block;border:1px solid var(--line);border-radius:10px;padding:12px 14px;text-decoration:none;color:var(--ink);background:var(--card)}
.rel a:hover{border-color:var(--accent)}.rel b{display:block}.rel span{font-size:13px;color:var(--muted)}
.dir h2{margin-top:28px}.dir ul{list-style:none;padding:0;margin:0;columns:3 240px;column-gap:24px}.dir li{break-inside:avoid;padding:5px 0;border-bottom:1px solid var(--line)}.dir li a{text-decoration:none;font-weight:600}.dir li span{color:var(--muted);font-size:14px}
.news{display:grid;gap:10px}.news article{border:1px solid var(--line);border-radius:10px;padding:12px 14px;background:var(--card)}.news a{text-decoration:none;color:var(--ink)}.news a:hover b{text-decoration:underline}.news b{font:600 16px/1.35 "Space Grotesk",system-ui,sans-serif}.news p{margin:4px 0;font-size:15px}.news span{font-size:13px;color:var(--muted)}
.note{font-size:14px;color:var(--muted);border-left:3px solid var(--line);padding-left:12px;margin-top:20px}
footer{margin-top:48px;background:var(--zone);border-top:1px solid var(--line);padding-block:24px 32px;font-size:14px;color:var(--muted)}
footer .in{display:flex;flex-wrap:wrap;gap:10px 24px;justify-content:space-between}footer b{color:var(--ink)}footer nav{display:flex;gap:16px}
.bbar{display:none}
@media(max-width:900px){.nav{display:none}.bbar{display:grid;grid-template-columns:repeat(5,1fr);position:fixed;left:0;right:0;bottom:0;z-index:40;background:var(--bg);border-top:1px solid var(--line);padding:6px 4px calc(6px + env(safe-area-inset-bottom,0px))}.bbar a{display:flex;flex-direction:column;align-items:center;gap:3px;padding:6px 0;font:600 11px "Inter",system-ui,sans-serif;color:var(--muted);text-decoration:none}.bbar a[aria-current=page]{color:var(--accent)}.bbar svg{width:23px;height:23px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}body{padding-bottom:calc(70px + env(safe-area-inset-bottom,0px))}}
@media(max-width:760px){.hero{grid-template-columns:minmax(0,1fr)}.price{font-size:32px}th,td{padding:8px 7px;font-size:14px}}
"""


def head(title, desc, url, depth, extra="", image=None, og_type="website"):
    r = "../" * depth
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(url)}">
<link rel="icon" href="{r}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{r}fonts/fonts.css">
<link rel="stylesheet" href="{r}assets/stock.css">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(url)}">
<meta property="og:image" content="{esc(image or SITE + "og.png")}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="robots" content="max-image-preview:large">
<link rel="manifest" href="{r}manifest.webmanifest">
<link rel="alternate" type="application/rss+xml" title="InvestPulse news" href="{r}rss.xml">
<meta name="theme-color" content="#0b1022">
<meta name="twitter:card" content="summary_large_image">
{extra}</head>
<body>
<header class="top band"><div class="in"><a class="brand" href="{r}">{BRAND}</a>
<nav class="nav" aria-label="Main"><a href="{r}#home">Home</a><a href="{r}news/">Business News</a><a href="{r}#us">Markets</a><a href="{r}#screener">Market Explorer</a><a href="{r}stock/">Stock pages</a><a href="{r}contact/">Contact us</a></nav></div></header>
<main class="band"><div class="in">
"""


def foot(depth, cur="stock"):
    r = "../" * depth
    a_s = ' aria-current="page"' if cur == "stock" else ""
    a_n = ' aria-current="page"' if cur == "news" else ""
    return f"""</div></main>
<footer class="band"><div class="in"><p><b>Aggregated analyst ratings for information only — not investment advice.</b><br>Data may be delayed, incomplete or contain errors. Ratings are third-party analyst opinions.</p>
<nav aria-label="Legal"><a href="{r}news/">News archive</a><a href="{r}stock/">Stock pages</a><a href="{r}about/">About</a><a href="{r}contact/">Contact us</a><a href="{r}rss.xml">RSS feed</a><a href="{r}impressum.html">Impressum</a><a href="{r}datenschutz.html">Privacy</a></nav></div></footer>
<nav class="bbar" aria-label="Sections"><a href="{r}#home"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/></svg>Home</a><a href="{r}news/"{a_n}><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 8h10M7 12h10M7 16h6"/></svg>Business News</a><a href="{r}#us"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 17l5-6 4 4 8-9"/><path d="M14 6h6v6"/></svg>Markets</a><a href="{r}#screener"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4M8 11h6M11 8v6"/></svg>Explorer</a><a href="{r}stock/"{a_s}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16v16H4z"/><path d="M8 9h8M8 13h8M8 17h5"/></svg>Stock pages</a></nav>
<script src="{r}assets/company-info.js?v=4" defer></script>
</body>
</html>
"""


def collect(data):
    """Latest appearance of every stock across the archive, plus its rating history."""
    latest, hist = {}, {}
    for day in data["days"]:  # newest first
        for m in day["markets"]:
            for s in m["stocks"]:
                k = (m["id"], s["t"])
                hist.setdefault(k, []).append((day, s))
                if k not in latest:
                    latest[k] = (day, m, s)
    return latest, hist


def stock_page(k, latest, hist, today, news=()):
    day, m, s = latest[k]
    mid, t = k
    sl = slug(mid, t)
    url = f"{SITE}stock/{sl}/"
    n_an, pt, up = cons_info(s)
    rating = CN.get(s.get("cat"), s.get("cat") or "n/a")
    cur = day is today
    asof = day.get("label", day["date"])
    desc = (f"{s['n']} ({EXN[mid]}: {t}) analyst consensus: {rating}"
            + (f" from {n_an} analysts" if n_an else "")
            + (f", average price target {pt}" if pt else "")
            + (f" ({pct(up)} vs price)" if up is not None else "")
            + f". Price {s.get('p', 'n/a')} · data as of {asof}. Updated every weekday.")
    title = f"{s['n']} ({t}) analyst rating & price target · {BRAND}"
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Markets", "item": SITE},
        {"@type": "ListItem", "position": 2, "name": "Stock pages", "item": SITE + "stock/"},
        {"@type": "ListItem", "position": 3, "name": f"{s['n']} ({t})", "item": url}]}
    o = [head(title, desc, url, 2, f'<script type="application/ld+json">{json.dumps(ld)}</script>\n')]
    o.append(f'<p class="crumbs"><a href="../../">Markets</a> › <a href="../../#{mid}">{EXN[mid]}</a> › {esc(t)}</p>')
    o.append(f'<h1>{esc(s["n"])}<small>{esc(EXN[mid])}: {esc(t)}</small></h1>')
    o.append('<div class="meta">' + "".join(f'<span class="tag">{esc(x)}</span>' for x in
             [EXFULL[mid], s.get("ind")] if x) + "</div>")
    if not cur:
        o.append(f'<p class="note">This stock is no longer in the daily list. Figures are from the last day it was covered: {esc(asof)}.</p>')
    c = s.get("c")
    o.append('<div class="hero"><div class="box">')
    o.append(f'<div><span class="price">{esc(s.get("p", "n/a"))}</span>'
             + (f'<span class="chg {cls(c)}">{pct(c)}</span>' if c is not None else "") + "</div>")
    o.append(f'<p class="small">{esc(s.get("pt") or "")}</p>')
    if s.get("why"):
        o.append(f'<p class="why">{esc(s["why"])}</p>')
    o.append('</div><div class="box">')
    o.append(f'<span class="rb b{esc(s.get("cat"))}">{esc(rating)}</span> <span class="small">analyst consensus</span>')
    o.append('<dl class="kv">')
    rows = [("Analysts", n_an), ("Average price target", pt), ("Upside to target", pct(up) if up is not None else None),
            ("Market cap (USD, approx.)", big(s.get("mc"))), ("Industry", s.get("ind"))]
    for a, b in rows:
        o.append(f"<dt>{a}</dt><dd>{esc(b) if b is not None else '–'}</dd>")
    o.append("</dl>")
    o.append(f'<p class="small" style="margin-top:12px">{esc(s.get("cons", ""))}</p></div></div>')

    o.append("<h2>Price history</h2><div class=\"box chart\">" + chart(s) + '<p class="small">Closing prices on these dates; missing points weren’t verified.</p></div>')
    h = s.get("h") or []
    if any(v is not None for v in h):
        o.append('<div class="scroll" style="margin-top:12px"><table><thead><tr><th>Period</th><th class="r">Close then</th><th class="r">Change since</th></tr></thead><tbody>')
        for i, v in enumerate(h):
            ch = (s["pn"] / v - 1) * 100 if v and s.get("pn") else None
            o.append(f'<tr><td>{HL[i]} ago</td><td class="r">{f"{v:,.2f}" if v is not None else "–"}</td><td class="r {cls(ch)}">{pct(ch)}</td></tr>')
        o.append("</tbody></table></div>")

    an = s.get("an") or []
    if an:
        o.append('<h2>Latest analyst ratings</h2><div class="scroll"><table><thead><tr><th>Date</th><th>Firm</th><th>Analyst</th><th>Action</th><th>Rating</th><th class="r">Price target</th></tr></thead><tbody>')
        for r in an:
            r = list(r) + [""] * (6 - len(r))
            o.append(f"<tr><td>{esc(r[5])}</td><td>{esc(r[1])}</td><td>{esc(r[0])}</td><td>{esc(r[3])}</td><td>{esc(r[2])}</td><td class=\"r\">{esc(r[4])}</td></tr>")
        o.append("</tbody></table></div>")

    hs = hist.get(k, [])
    if len(hs) > 1:
        o.append('<h2>Rating history on InvestPulse</h2><div class="scroll"><table><thead><tr><th>Date</th><th>Consensus</th><th class="r">Price</th><th class="r">Day move</th></tr></thead><tbody>')
        for d, x in hs[:30]:
            o.append(f'<tr><td>{esc(d.get("label", d["date"]))}</td><td>{esc(CN.get(x.get("cat"), x.get("cat")))}</td><td class="r">{esc(x.get("p", "–"))}</td><td class="r {cls(x.get("c"))}">{pct(x.get("c"))}</td></tr>')
        o.append("</tbody></table></div>")

    rel_news = [n for n in news if [mid, t] in (n.get("tk") or [])][:6]
    if rel_news:
        o.append('<h2>Related news</h2><div class="news">')
        for n in rel_news:
            when = str(n.get("t", ""))[:10]
            nid = re.sub(r"[^a-z0-9-]+", "-", str(n.get("id") or "").lower()).strip("-")
            o.append(f'<article><a href="../../news/{nid}/"><b>{esc(n.get("h"))}</b></a>'
                     f'<p>{esc(n.get("s"))}</p><span>{esc(n.get("src"))} · {esc(when)} · <a href="{esc(n.get("u"))}" rel="noopener" target="_blank">Source ↗</a></span></article>')
        o.append("</div>")

    links = []
    if s.get("ir"):
        links.append(f'<a href="{esc(s["ir"])}" rel="noopener" target="_blank">Company investor relations</a>')
    if s.get("src"):
        links.append(f'<a href="{esc(s["src"])}" rel="noopener nofollow" target="_blank">Rating source</a>')
    links.append(f'<a href="../../#{mid}">{EXN[mid]} market today</a>')
    o.append('<div class="links">' + "".join(links) + "</div>")

    o.append(news_pages.social_block(esc, news_pages.clean_name(s["n"]) or t, news_pages.SUBM.get(mid, news_pages.SUBM["us"]), "$" + t if mid == "us" else ""))

    if s.get("ind"):
        rel = [(kk, v) for kk, v in latest.items() if kk != k and v[2].get("ind") == s.get("ind") and v[0] is today]
        rel.sort(key=lambda kv: -(kv[1][2].get("mc") or 0))
        if rel:
            o.append(f'<h2>Other {esc(s["ind"])} stocks</h2><div class="rel">')
            for kk, (_, mm, ss) in rel[:8]:
                o.append(f'<a href="../{slug(*kk)}/"><b>{esc(ss["n"])}</b><span>{esc(EXN[kk[0]])}: {esc(ss["t"])} · {esc(CN.get(ss.get("cat"), ""))}</span></a>')
            o.append("</div>")
    o.append(f'<p class="note">Consensus ratings are collected from third-party analyst polls and may lag the latest changes. Prices are in the stock’s own currency. Last updated: {esc(today.get("label", today["date"]))}.</p>')
    o.append(foot(2))
    return sl, "".join(o)


def directory(latest, today):
    title = f"Stock pages: analyst ratings for NASDAQ, LSE, XETRA and NSE/BSE stocks · {BRAND}"
    desc = "Analyst consensus, price targets and price history for the largest NASDAQ, London Stock Exchange, Xetra (DAX) and NSE/BSE stocks. Updated every weekday."
    o = [head(title, desc, SITE + "stock/", 1)]
    o.append('<p class="crumbs"><a href="../">Markets</a> › Stock pages</p><h1>Stock pages</h1>')
    o.append(f'<p class="muted">{sum(1 for v in latest.values() if v[0] is today)} stocks covered today · {esc(today.get("label", today["date"]))}</p><div class="dir">')
    for mid in ("us", "uk", "de", "in"):
        items = sorted([(k, v) for k, v in latest.items() if k[0] == mid], key=lambda kv: kv[1][2]["n"].lower())
        if not items:
            continue
        o.append(f"<h2>{EXFULL[mid]}</h2><ul>")
        for k, (d, m, s) in items:
            o.append(f'<li><a href="{slug(*k)}/">{esc(s["n"])}</a> <span>{esc(s["t"])} · {esc(CN.get(s.get("cat"), ""))}</span></li>')
        o.append("</ul>")
    o.append("</div>" + foot(1))
    return "".join(o)



def write_company_prices(data, outdir):
    """Latest price of every tracked stock, for the company-info bubbles on story and stock pages."""
    day = (data.get("days") or [{}])[0]
    out = {}
    for m in day.get("markets", []):
        for s in m.get("stocks", []):
            out[f'{m["id"]}:{s["t"]}'] = {"p": s.get("p"), "pn": s.get("pn"), "c": s.get("c"), "pt": s.get("pt"), "n": s.get("n")}
    doc = {"t": day.get("label", ""), "s": out}
    with open(os.path.join(outdir, "assets", "company-prices.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
    write_company_news(data, outdir)


def write_company_news(data, outdir):
    """Latest InvestPulse stories naming each company, for the "In the news" bubble."""
    path = os.path.join(outdir, "assets", "companies.json")
    if not os.path.exists(path):
        return
    comp = json.load(open(path, encoding="utf-8")).get("c", [])
    alias = {}
    for c in comp:
        for a in c.get("a") or [c.get("n")]:
            if a and len(a) > 1:
                alias.setdefault(a, c["id"])
    if not alias:
        return
    names = sorted(alias, key=len, reverse=True)
    rx = re.compile(r"(?<![\w&\u00C0-\u024F])(" + "|".join(re.escape(a) for a in names) + r")(?![\w&\u00C0-\u024F])")
    tk = {f'{c["k"]}': c["id"] for c in comp if c.get("k")}
    news = sorted([n for n in (data.get("news") or []) if n.get("id") and n.get("h")], key=lambda n: n.get("t", ""), reverse=True)
    out = {}
    for n in news:
        ids = set()
        for m in rx.finditer(" ".join([n.get("h", ""), n.get("s", ""), n.get("w", "")])):
            ids.add(alias[m.group(1)])
        for pair in n.get("tk") or []:
            k = f"{pair[0]}:{pair[1]}"
            if k in tk:
                ids.add(tk[k])
        for i in ids:
            lst = out.setdefault(i, [])
            if len(lst) < 4:
                lst.append([n["id"], n["h"], n.get("t", "")])
    with open(os.path.join(outdir, "assets", "company-news.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))


def generate(page_html, outdir):
    m = re.search(r'<script id="blog-data" type="application/json">(.*?)</script>', page_html, re.S)
    data = json.loads(m.group(1))
    today = data["days"][0]
    latest, hist = collect(data)
    news = sorted([n for n in (data.get("news") or []) if n.get("h") and n.get("u")], key=lambda n: n.get("t", ""), reverse=True)
    os.makedirs(os.path.join(outdir, "assets"), exist_ok=True)
    css = CSS.replace('@import url("../fonts/fonts.css");\n', "")
    open(os.path.join(outdir, "assets", "stock.css"), "w", encoding="utf-8").write(css)
    write_company_prices(data, outdir)
    urls = [(SITE, "daily", "1.0"), (SITE + "stock/", "daily", "0.8")]
    for k in latest:
        sl, page = stock_page(k, latest, hist, today, news)
        d = os.path.join(outdir, "stock", sl)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page)
        urls.append((f"{SITE}stock/{sl}/", "daily", "0.7"))
    open(os.path.join(outdir, "stock", "index.html"), "w", encoding="utf-8").write(directory(latest, today))
    open(os.path.join(outdir, "assets", "stock.css"), "a", encoding="utf-8").write(news_pages.NEWS_CSS)
    nurls, n_news = news_pages.generate_news(data, outdir, sys.modules[__name__])
    urls += [(SITE + "impressum.html", "yearly", "0.1"), (SITE + "datenschutz.html", "yearly", "0.1")]
    lm = today["date"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, f, p in urls:
        sm.append(f"<url><loc>{esc(u)}</loc><lastmod>{lm}</lastmod><changefreq>{f}</changefreq><priority>{p}</priority></url>")
    for u, f, p, d in nurls:
        sm.append(f"<url><loc>{esc(u)}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + f"<changefreq>{f}</changefreq><priority>{p}</priority></url>")
    sm.append("</urlset>")
    open(os.path.join(outdir, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")
    open(os.path.join(outdir, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\nSitemap: {SITE}news-sitemap.xml\n")
    return len(latest)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    n = generate(open(sys.argv[1], encoding="utf-8").read(), sys.argv[2])
    print(f"seo_pages: {n} stock pages + news pages written")
