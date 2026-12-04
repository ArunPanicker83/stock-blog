#!/usr/bin/env python3
"""News pages for investpulse.uk so search engines can find every story.

Called from seo_pages.generate(); writes, next to index.html:
  news/<story-id>/index.html       one page per story (NewsArticle data, share image)
  news/<story-id>/share.jpg        1200x630 share image (headline on the brand
                                   background; made once, only if Playwright is available)
  news/index.html                  all current stories, newest first
  news/<region>/, news/<sector>/   hub per region and per sector
  news/<YYYY-MM-DD>/               daily digest
  about/index.html                 who runs the site and the editorial rules
  news-sitemap.xml                 Google News sitemap (last 48 hours)
  rss.xml                          RSS feed of the 50 newest stories
Story pages that drop out of the 15-day window are kept on disk (old links keep
working) and stay in sitemap.xml.
"""
import datetime
import json
import os
import re
import urllib.parse

REG = {"global": "Global", "americas": "Americas", "europe": "Europe & UK", "india": "India",
       "apac": "Asia-Pacific", "mea": "Middle East & Africa"}
SEC = {"markets": "Markets", "economy": "Economy & central banks", "tech": "Tech", "finance": "Banks & finance",
       "energy": "Energy & commodities", "health": "Healthcare", "consumer": "Consumer & retail",
       "industrials": "Industrials & defence"}
WINDOW_DAYS = 15

NEWS_CSS = """
.story h1{font-size:clamp(26px,4.2vw,38px);line-height:1.15}
.story .meta{margin-top:14px}
.story .dek{font-size:19px;line-height:1.6;margin:20px 0 0;max-width:68ch}
.story .wim{margin-top:18px;border-left:4px solid var(--accent);background:var(--zone);border-radius:0 10px 10px 0;padding:12px 16px;max-width:68ch}
.story .wim b{display:block;font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin-bottom:2px}
.cta{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}
.btn{display:inline-flex;align-items:center;gap:8px;font-weight:700;font-size:15px;text-decoration:none;border-radius:10px;padding:11px 16px;border:1px solid var(--line);color:var(--ink);background:var(--card)}
.btn.pri{background:linear-gradient(90deg,#6366f1,#14b8a6);color:#fff;border:0}
.btn:hover{border-color:var(--accent)}
.when{font-size:14px;color:var(--muted);margin-top:10px}
.nl{display:grid;gap:10px}
.nl article{border:1px solid var(--line);border-radius:12px;padding:14px 16px;background:var(--card)}
.nl a{text-decoration:none;color:var(--ink)}.nl a:hover b{text-decoration:underline}
.nl b{display:block;font:600 17px/1.35 "Space Grotesk",system-ui,sans-serif}
.nl p{margin:6px 0 4px;font-size:15px}
.nl span{font-size:13px;color:var(--muted)}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 4px}
.chips a{font-size:14px;font-weight:600;text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:6px 12px;color:var(--ink);background:var(--card)}
.chips a:hover,.chips a[aria-current=page]{border-color:var(--accent);color:var(--accent)}
.dayh{font:600 14px "Inter",system-ui,sans-serif;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:26px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
.about p,.about li{max-width:70ch}
.story .lsn{margin-top:14px;padding:7px 14px;font-size:14px;cursor:pointer}
@media(max-width:700px){.chips{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin:10px -16px 0;padding:0 16px 4px}.chips::-webkit-scrollbar{display:none}.chips a{flex:none}.story .dek{font-size:17px}.btn{width:100%;justify-content:center}}
"""


SUBM = {"us": ["stocks", "investing", "wallstreetbets"], "uk": ["UKInvesting", "investing", "stocks"],
        "de": ["Finanzen", "eupersonalfinance", "investing"],
        "in": ["IndianStockMarket", "IndiaInvestments", "IndianStreetBets"]}
SUBR = {"india": SUBM["in"], "americas": SUBM["us"], "europe": ["UKInvesting", "eupersonalfinance", "investing"],
        "apac": ["investing", "stocks", "economics"], "mea": ["investing", "economics", "worldnews"],
        "global": ["economics", "investing", "stocks"]}
SUBS = {"tech": "technology", "economy": "economics", "energy": "energy", "finance": "finance", "health": "medicine"}
_STOP = set("A An The And Or Of To In On For With As At By From After Before Over Under Into Its It Is Are Be Up Down New Says Say Set Sets Their Than More Less Why How What".split())


def clean_name(n):
    n = re.sub(r"\b(plc|inc\.?|ltd\.?|limited|corp(oration)?\.?|holdings?|group|co\.?|company|the)\b", "", str(n or ""), flags=re.I)
    return re.sub(r"\s+", " ", re.sub(r"[(),.]", " ", n)).strip()


def news_query(n, names):
    tk = [clean_name(names.get((x[0], x[1]))) for x in (n.get("tk") or []) if isinstance(x, list) and names.get((x[0], x[1]))]
    if tk:
        return " OR ".join(tk[:3])
    w = [re.sub(r"[^\w&-]", "", x) for x in re.sub(r"[’']s\b", "", n.get("h", "")).split()]
    w = [x for x in w if x]
    caps = [x for x in w if x[0].isupper() and x not in _STOP and len(x) > 1]
    if caps:
        return " ".join(caps[:2])
    return " ".join([x for x in w if x.capitalize() not in _STOP and not re.search(r"\d", x)][:3])


def social_block(esc, q, subs, xtag=""):
    """Static 'What people are saying' links (no third-party scripts)."""
    qq = urllib.parse.quote(q)
    xq = urllib.parse.quote(f"{xtag} OR ({q})" if xtag else q)
    rows = [("All of Reddit", "Newest posts from the past week", f"https://www.reddit.com/search/?q={qq}&sort=new&t=week")]
    rows += [(f"r/{s}", "Newest posts in this community", f"https://www.reddit.com/r/{s}/search/?q={qq}&restrict_sr=1&sort=new") for s in subs]
    rows += [("X · latest posts", "Live posts as they come in", f"https://x.com/search?q={xq}&f=live"),
             ("X · top posts", "The most-shared posts", f"https://x.com/search?q={xq}&f=top")]
    o = ['<h2>What people are saying</h2><p class="small">Live searches on Reddit and X for “' + esc(q) + '”. Posts there are personal opinions from the public; '
         'InvestPulse doesn’t check them, and they are not investment advice.</p><div class="rel">']
    o += [f'<a href="{esc(u)}" rel="noopener nofollow" target="_blank"><b>{esc(a)} ↗</b><span>{esc(b)}</span></a>' for a, b, u in rows]
    o.append("</div>")
    return "".join(o)


def sid(n):
    return re.sub(r"[^a-z0-9-]+", "-", str(n.get("id") or "").lower()).strip("-")


def ptime(t):
    try:
        return datetime.datetime.fromisoformat(str(t).replace("Z", "+00:00"))
    except ValueError:
        return None


def nice(t):
    d = ptime(t)
    return d.strftime("%-d %B %Y, %H:%M UTC") if d else ""


def nice_day(dkey):
    d = datetime.date.fromisoformat(dkey)
    return d.strftime("%A %-d %B %Y")


def share_html(n, font_dir):
    import html as _h
    e = _h.escape
    reg, sec = REG.get(n.get("r"), ""), SEC.get(n.get("sec"), "")
    d = ptime(n.get("t"))
    h = n.get("h", "")
    fs = 66 if len(h) < 60 else 58 if len(h) < 80 else 50
    import base64

    def b64(fn):
        try:
            return base64.b64encode(open(os.path.join(font_dir, fn), "rb").read()).decode()
        except OSError:
            return ""
    ff = "".join(f"@font-face{{font-family:'{f}';font-weight:{w};src:url(data:font/woff2;base64,{b64(fn)}) format('woff2')}}"
                 for f, w, fn in [("SG", 700, "space-grotesk-latin-700-normal.woff2"), ("IN", 500, "inter-latin-500-normal.woff2"),
                                  ("IN", 700, "inter-latin-700-normal.woff2")])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{ff}
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;overflow:hidden;color:#fff;font-family:IN,sans-serif;position:relative;
background:radial-gradient(60% 90% at 0% 0%,rgba(99,102,241,.6),transparent 60%),radial-gradient(50% 90% at 100% 0%,rgba(20,184,166,.45),transparent 60%),radial-gradient(40% 70% at 75% 120%,rgba(168,85,247,.4),transparent 65%),linear-gradient(135deg,#070a17,#0d1430 55%,#0a1226)}}
body::before{{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.06) 1px,transparent 1px);background-size:48px 48px;-webkit-mask-image:linear-gradient(180deg,#000,transparent 85%)}}
.w{{position:absolute;inset:64px 72px;display:flex;flex-direction:column}}
.k{{font:700 22px IN;letter-spacing:.12em;text-transform:uppercase;color:#a5b4fc;display:flex;gap:14px;align-items:center}}
.k i{{width:30px;height:3px;border-radius:2px;background:linear-gradient(90deg,#6366f1,#14b8a6)}}
h1{{font:700 {fs}px/1.12 SG;letter-spacing:-.02em;margin-top:30px;max-width:1040px;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}}
.f{{margin-top:auto;display:flex;justify-content:space-between;align-items:center}}
.b{{display:flex;gap:14px;align-items:center;font:700 32px SG}}
.b svg{{width:52px;height:52px}}
.d{{font:500 22px IN;color:#c7d2fe}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:8px;background:linear-gradient(90deg,#6366f1,#14b8a6,#a855f7)}}
</style></head><body><div class="w"><div class="k"><i></i>{e(reg)}{' · ' + e(sec) if sec else ''}</div><h1>{e(h)}</h1>
<div class="f"><div class="b"><svg viewBox="0 0 64 64"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#312e81"/><stop offset="1" stop-color="#0d1430"/></linearGradient><linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="#818cf8"/><stop offset="1" stop-color="#2dd4bf"/></linearGradient></defs><rect width="64" height="64" rx="14" fill="url(#g)" stroke="rgba(255,255,255,.25)"/><path d="M10 40 L22 40 L28 22 L36 46 L42 32 L54 32" fill="none" stroke="url(#l)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>InvestPulse</div>
<div class="d">{e(d.strftime('%-d %B %Y') if d else '')} · investpulse.uk</div></div></div><div class="bar"></div></body></html>"""


def make_share_images(items, outdir):
    """Render share.jpg for stories that don't have one yet. Skips quietly if Playwright is missing."""
    todo = [n for n in items if not os.path.exists(os.path.join(outdir, "news", sid(n), "share.jpg"))]
    if not todo:
        return 0
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        return 0
    font_dir = os.path.abspath(os.path.join(outdir, "fonts"))
    made = 0
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 1200, "height": 630})
            for n in todo:
                pg.set_content(share_html(n, font_dir), wait_until="load")
                pg.wait_for_timeout(60)
                d = os.path.join(outdir, "news", sid(n))
                os.makedirs(d, exist_ok=True)
                pg.screenshot(path=os.path.join(d, "share.jpg"), type="jpeg", quality=82)
                made += 1
            b.close()
    except Exception as ex:  # never let images break the build
        print(f"news_pages: share images skipped ({ex.__class__.__name__})")
    return made


def generate_news(data, outdir, H):
    """H is the seo_pages module (head/foot/esc/slug/SITE/BRAND/EXN)."""
    esc, SITE, BRAND = H.esc, H.SITE, H.BRAND
    now = datetime.datetime.now(datetime.timezone.utc)
    allnews = [n for n in (data.get("news") or []) if n.get("h") and n.get("u") and sid(n) and ptime(n.get("t"))]
    allnews.sort(key=lambda n: n["t"], reverse=True)
    cur = [n for n in allnews if (now - ptime(n["t"])).days < WINDOW_DAYS]
    stock_names = {}
    for day in data.get("days", []):
        for m in day.get("markets", []):
            for s in m.get("stocks", []):
                stock_names.setdefault((m["id"], s["t"]), s["n"])

    make_share_images(allnews, outdir)

    def img_url(n):
        return f"{SITE}news/{sid(n)}/share.jpg" if os.path.exists(os.path.join(outdir, "news", sid(n), "share.jpg")) else f"{SITE}og.png"

    def card(n, depth, full=True):
        r = "../" * depth
        return (f'<article><a href="{r}news/{sid(n)}/"><b>{esc(n["h"])}</b></a>' + (f'<p>{esc(n.get("s", ""))}</p>' if full else "") +
                f'<span>{esc(REG.get(n.get("r"), ""))} · {esc(SEC.get(n.get("sec"), ""))} · {esc(n.get("src", ""))} · {esc(nice(n["t"]))}</span></article>')

    def listing(items, depth, by_day=True):
        o, last = [], None
        for n in items:
            k = n["t"][:10]
            if by_day and k != last:
                if last is not None:
                    o.append("</div>")
                o.append(f'<h2 class="dayh">{esc(nice_day(k))}</h2><div class="nl">')
                last = k
            elif not o:
                o.append('<div class="nl">')
            o.append(card(n, depth, by_day))
        if o:
            o.append("</div>")
        return "".join(o)

    def chips(depth, current=""):
        r = "../" * depth
        o = ['<nav class="chips" aria-label="Regions">', f'<a href="{r}news/"{" aria-current=page" if current == "" else ""}>All news</a>']
        o += [f'<a href="{r}news/{k}/"{" aria-current=page" if current == k else ""}>{esc(v)}</a>' for k, v in REG.items()]
        o.append('</nav><nav class="chips" aria-label="Sectors">')
        o += [f'<a href="{r}news/{k}/"{" aria-current=page" if current == k else ""}>{esc(v)}</a>' for k, v in SEC.items()]
        o.append("</nav>")
        return "".join(o)

    def write(rel, page):
        d = os.path.join(outdir, rel)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page)

    # story pages
    for n in allnews:
        url = f"{SITE}news/{sid(n)}/"
        reg, sec = REG.get(n.get("r"), ""), SEC.get(n.get("sec"), "")
        desc = (n.get("s") or n["h"])[:300]
        ld = [{"@context": "https://schema.org", "@type": "NewsArticle", "headline": n["h"][:110], "description": desc,
               "image": [img_url(n)], "datePublished": n["t"], "dateModified": n["t"], "articleSection": sec,
               "author": {"@type": "Organization", "name": BRAND, "url": SITE},
               "publisher": {"@type": "Organization", "name": BRAND, "url": SITE,
                             "logo": {"@type": "ImageObject", "url": SITE + "icons/icon-512.png"}},
               "mainEntityOfPage": url, "isBasedOn": n.get("u")},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "Business News", "item": SITE + "news/"},
                  {"@type": "ListItem", "position": 2, "name": reg, "item": f"{SITE}news/{n.get('r')}/"},
                  {"@type": "ListItem", "position": 3, "name": n["h"][:110], "item": url}]}]
        extra = (f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
                 f'<meta property="article:published_time" content="{esc(n["t"])}">\n<meta property="article:section" content="{esc(sec)}">\n')
        o = [H.head(f'{n["h"]} · {BRAND}', desc, url, 2, extra, image=img_url(n), og_type="article")]
        o.append(f'<p class="crumbs"><a href="../">Business News</a> › <a href="../{esc(n.get("r"))}/">{esc(reg)}</a> › <a href="../{esc(n.get("sec"))}/">{esc(sec)}</a></p>')
        o.append(f'<article class="story"><h1>{esc(n["h"])}</h1>')
        o.append(f'<p class="when">Published {esc(nice(n["t"]))} · Source: {esc(n.get("src", ""))}</p>')
        o.append(f'<div class="meta"><a class="tag" href="../{esc(n.get("r"))}/">{esc(reg)}</a><a class="tag" href="../{esc(n.get("sec"))}/">{esc(sec)}</a>'
                 + ('<span class="tag">Top story</span>' if n.get("top") else "") + "</div>")
        o.append('<button type="button" class="btn lsn" id="lsn" hidden>▶ Listen</button>')
        o.append(f'<p class="dek">{esc(n.get("s", ""))}</p>')
        if n.get("w"):
            o.append(f'<div class="wim"><b>Why it matters</b>{esc(n["w"])}</div>')
        tw = f'https://wa.me/?text={esc(urllib.parse.quote(n["h"] + " " + url))}'
        li = f'https://www.linkedin.com/sharing/share-offsite/?url={esc(urllib.parse.quote(url))}'
        o.append(f'<div class="cta"><a class="btn pri" href="{esc(n["u"])}" rel="noopener" target="_blank">Read the full story at {esc(n.get("src", "the source"))} ↗</a>'
                 + (' <span class="small">(subscription)</span>' if n.get("paid") else "")
                 + f'<a class="btn" href="{tw}" rel="noopener" target="_blank">Share on WhatsApp</a><a class="btn" href="{li}" rel="noopener" target="_blank">Share on LinkedIn</a></div></article>')
        tks = [tuple(x) for x in (n.get("tk") or []) if isinstance(x, list) and len(x) == 2]
        if tks:
            o.append('<h2>Stocks in this story</h2><div class="rel">')
            for mid, t in tks:
                o.append(f'<a href="../../stock/{H.slug(mid, t)}/"><b>{esc(stock_names.get((mid, t), t))}</b><span>{esc(H.EXN.get(mid, ""))}: {esc(t)} · analyst rating & price</span></a>')
            o.append("</div>")
        subs = list(dict.fromkeys(SUBR.get(n.get("r"), SUBR["global"]) + ([SUBS[n["sec"]]] if n.get("sec") in SUBS else [])))[:4]
        o.append(social_block(esc, news_query(n, stock_names), subs))
        more = [x for x in cur if x is not n and x.get("sec") == n.get("sec")][:5]
        if more:
            o.append(f'<h2>More {esc(sec)} news</h2>' + listing(more, 2, by_day=False))
        more_r = [x for x in cur if x is not n and x.get("r") == n.get("r") and x not in more][:5]
        if more_r:
            o.append(f'<h2>More from {esc(reg)}</h2>' + listing(more_r, 2, by_day=False))
        o.append("""<script>(function(){var b=document.getElementById('lsn');if(!b||!('speechSynthesis' in window))return;b.hidden=false;
var a=document.querySelector('.story');function txt(){return [a.querySelector('h1').textContent,a.querySelector('.dek').textContent,(a.querySelector('.wim')||{textContent:''}).textContent].join('. ').replace(/(\\d)%/g,'$1 percent');}
b.addEventListener('click',function(){if(speechSynthesis.speaking){speechSynthesis.cancel();b.textContent='\u25B6 Listen';return;}
var u=new SpeechSynthesisUtterance(txt());var v=speechSynthesis.getVoices().filter(function(x){return /^en-GB/i.test(x.lang)})[0];if(v)u.voice=v;u.lang=v?v.lang:'en-GB';
u.onend=u.onerror=function(){b.textContent='\u25B6 Listen';};speechSynthesis.speak(u);b.textContent='\u25A0 Stop';});})();</script>""")
        o.append('<p class="note">InvestPulse summarises the news in its own words and links to the original report. For information only — not investment advice.</p>')
        o.append(H.foot(2, "news"))
        write(os.path.join("news", sid(n)), "".join(o))

    # hubs
    def hub(rel, title, h1, desc, items, depth, current):
        o = [H.head(f"{title} · {BRAND}", desc, SITE + rel + "/", depth)]
        r = "../" * depth
        o.append(f'<p class="crumbs"><a href="{r}">Home</a> › <a href="{r}news/">Business News</a></p><h1>{esc(h1)}</h1>'
                 f'<p class="muted">{len(items)} stories from the last {WINDOW_DAYS} days, summarised in plain English with a link to every source.</p>')
        o.append(chips(depth, current))
        o.append(listing(items, depth) if items else '<p class="muted">No stories in the last 15 days.</p>')
        o.append(H.foot(depth, "news"))
        write(rel, "".join(o))

    hub("news", "Business & market news", "Business & market news",
        "The day's most important business, economy and market news from around the world, by region and sector, in plain English.", cur, 1, "")
    for k, v in REG.items():
        hub(f"news/{k}", f"{v} business & market news", f"{v} news",
            f"Latest {v} business, economy and stock market news, summarised in plain English with links to every source.",
            [n for n in cur if n.get("r") == k], 2, k)
    for k, v in SEC.items():
        hub(f"news/{k}", f"{v} news", f"{v} news",
            f"Latest {v.lower()} news from around the world, summarised in plain English with links to every source.",
            [n for n in cur if n.get("sec") == k], 2, k)
    days = sorted({n["t"][:10] for n in cur}, reverse=True)
    for dk in days:
        items = [n for n in cur if n["t"][:10] == dk]
        hub(f"news/{dk}", f"Business & market news, {nice_day(dk)}", f"News on {nice_day(dk)}",
            f"Business and market news from {nice_day(dk)}: {len(items)} stories from around the world in plain English.", items, 2, "-")

    # about page
    o = [H.head(f"About {BRAND}", "Who runs InvestPulse, how stories and ratings are chosen, and how to get in touch.", SITE + "about/", 1)]
    o.append('<p class="crumbs"><a href="../">Home</a> › About</p><h1>About InvestPulse</h1><div class="about">')
    o.append("<p>InvestPulse is a free daily overview of business and market news and of what analysts think about the largest stocks on NASDAQ, the London Stock Exchange and India's NSE/BSE. It is run by Arun Panicker in Munich, Germany.</p>")
    o.append("<h2>How the news is made</h2><ul><li>Stories are picked for their importance to markets and the economy, across every region and sector.</li>"
             "<li>Every story is summarised in our own words, with a link to the original report. We never copy articles or get around paywalls.</li>"
             "<li>Facts and dates are checked against the source before publishing. Quotes are short and attributed.</li>"
             "<li>News is updated three times a day; each region and sector keeps stories from the last 15 days.</li></ul>")
    o.append("<h2>Stock ratings and prices</h2><ul><li>Ratings are the consensus of third-party analysts, collected from public sources and grouped as Strong Buy, Buy, Hold or Sell.</li>"
             "<li>Prices and index levels are updated through the trading day and may be delayed.</li></ul>")
    o.append("<h2>Not investment advice</h2><p>Everything on InvestPulse is for information only. It is not a recommendation to buy or sell any security. Please do your own research or speak to a licensed adviser.</p>")
    o.append('<h2>Contact and corrections</h2><p>Spotted a mistake? Email <a href="mailto:a.panicker@web.de">a.panicker@web.de</a> and it will be corrected. All contact options are on the <a href="../contact/">Contact us</a> page; legal details are in the <a href="../impressum.html">Impressum</a>.</p></div>')
    o.append(H.foot(1))
    write("about", "".join(o))

    # contact page (Google Play News policy: clearly labelled contact section)
    o = [H.head(f"Contact us | {BRAND}", "How to contact InvestPulse: email for corrections, feedback, app support and privacy questions.", SITE + "contact/", 1)]
    o.append('<p class="crumbs"><a href="../">Home</a> › Contact us</p><h1>Contact us</h1><div class="about">')
    o.append('<p>InvestPulse (website <a href="https://investpulse.uk/">investpulse.uk</a> and the InvestPulse Android app) is published by Arun Panicker in Munich, Germany.</p>')
    o.append('<h2>Email</h2><p><a href="mailto:a.panicker@web.de"><b>a.panicker@web.de</b></a></p>')
    o.append('<h2>Get in touch about</h2><ul><li><b>Corrections:</b> spotted a mistake in a story, a price or a rating? Tell us and it will be corrected.</li>'
             '<li><b>Feedback and suggestions</b> for the website or the app.</li>'
             '<li><b>App support:</b> problems installing or using the InvestPulse Android app.</li>'
             '<li><b>Privacy questions:</b> see also the <a href="../datenschutz.html">privacy policy</a>.</li></ul>')
    o.append('<h2>Postal address and legal details</h2><p>The full postal address and legal information are in the <a href="../impressum.html">Impressum</a>.</p></div>')
    o.append(H.foot(1))
    write("contact", "".join(o))

    # sitemap entries: every story page on disk (old ones too) + hubs
    urls = [(SITE + "news/", "hourly", "0.9", now.date().isoformat()), (SITE + "about/", "monthly", "0.3", None), (SITE + "contact/", "yearly", "0.3", None)]
    urls += [(f"{SITE}news/{k}/", "hourly", "0.7", now.date().isoformat()) for k in list(REG) + list(SEC)]
    urls += [(f"{SITE}news/{dk}/", "daily", "0.5", dk) for dk in days]
    known = {sid(n): n for n in allnews}
    nd = os.path.join(outdir, "news")
    for name in sorted(os.listdir(nd)) if os.path.isdir(nd) else []:
        if name.startswith("n") and os.path.exists(os.path.join(nd, name, "index.html")):
            n = known.get(name)
            urls.append((f"{SITE}news/{name}/", "weekly", "0.6", n["t"][:10] if n else None))

    # RSS feed: the 50 newest stories
    import email.utils
    rss = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>',
           f'<title>{BRAND}: markets &amp; business news</title><link>{SITE}news/</link>',
           '<description>The day\'s most important business, economy and market news, in plain English with a link to every source.</description>',
           f'<language>en</language><atom:link href="{SITE}rss.xml" rel="self" type="application/rss+xml"/>',
           f'<lastBuildDate>{email.utils.format_datetime(now)}</lastBuildDate>']
    for n in allnews[:50]:
        body = n.get("s", "") + ((" Why it matters: " + n["w"]) if n.get("w") else "")
        rss.append(f'<item><title>{esc(n["h"])}</title><link>{SITE}news/{sid(n)}/</link><guid isPermaLink="true">{SITE}news/{sid(n)}/</guid>'
                   f'<pubDate>{email.utils.format_datetime(ptime(n["t"]))}</pubDate><category>{esc(REG.get(n.get("r"), ""))}</category>'
                   f'<category>{esc(SEC.get(n.get("sec"), ""))}</category><description>{esc(body)} (Source: {esc(n.get("src", ""))})</description></item>')
    rss.append("</channel></rss>")
    open(os.path.join(outdir, "rss.xml"), "w", encoding="utf-8").write("\n".join(rss) + "\n")

    # Google News sitemap: stories from the last 48 hours
    gn = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">']
    for n in allnews:
        if (now - ptime(n["t"])).total_seconds() <= 48 * 3600:
            gn.append(f'<url><loc>{SITE}news/{sid(n)}/</loc><news:news><news:publication><news:name>{BRAND}</news:name>'
                      f'<news:language>en</news:language></news:publication><news:publication_date>{esc(n["t"])}</news:publication_date>'
                      f'<news:title>{esc(n["h"])}</news:title></news:news></url>')
    gn.append("</urlset>")
    open(os.path.join(outdir, "news-sitemap.xml"), "w", encoding="utf-8").write("\n".join(gn) + "\n")
    return urls, len(allnews)
