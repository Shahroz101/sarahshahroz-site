"""Shared page templates for sarahshahroz.com.

Every page on the site is rendered from here. An article page stores its own
metadata and raw body between markers, so build_site.py can re-render it any
time the design changes without touching the writing.
"""
import html
import json
import os
import re
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = "https://sarahshahroz.com"
ASSET_VERSION = "1"  # bump after changing css/theme.css or js/theme.js

# slug, name, description, article whose photo fronts the homepage tile
CATEGORIES = [
    ("living-room", "Living Room", "Sofas, curtains, coffee tables and layouts for the room everyone ends up in.", "sofa-wall-decor-ideas-that-finish-a-room"),
    ("bedroom", "Bedroom", "Bedding, lighting, color and storage for a room that lets you rest.", "pink-bedroom-ideas-that-feel-sophisticated"),
    ("kitchen", "Kitchen", "Counters, shelves, coffee corners and upgrades that still leave room to cook.", "kitchen-shelf-styling-ideas-with-room-to-breathe"),
    ("bathroom", "Bathroom", "Vanities, mirrors, storage and small changes that suit a hard-working room.", "styling-the-wall-above-your-toilet"),
    ("dining-room", "Dining Room", "Tables, centerpieces and seating for everyday meals and long dinners.", "spring-dining-room-decor-ideas"),
    ("entryway", "Entryway", "Benches, consoles and drop zones that make a good first impression.", "spring-console-table-ideas"),
    ("home-office", "Home Office", "Desks, lighting and layouts for getting work done at home.", "small-home-office-ideas-for-women"),
    ("kids-dorm-rooms", "Kids & Dorm Rooms", "Nurseries, playful bedrooms and dorm setups that stay organized.", "baby-girl-nursery-ideas"),
    ("outdoor-garden", "Outdoor & Garden", "Porches, patios, backyards and garden projects for every season.", "small-porch-ideas-that-feel-intentional"),
    ("wall-decor", "Wall Decor", "Gallery walls, molding, ledges and ways to fill a blank wall.", "picture-ledge-decorating-ideas"),
    ("seasonal-holidays", "Seasonal & Holidays", "Decorating for Christmas, Valentine's Day and every season in between.", "valentines-day-surprise-decor-ideas"),
    ("entertaining", "Entertaining", "Tables, treats and party setups for having people over.", "themed-dessert-boards-people-actually-finish"),
    ("decorating", "Decorating", "Styling, color and whole-home ideas that work in any room.", "how-to-live-the-cottagecore-look"),
]
CAT_NAME = {c[0]: c[1] for c in CATEGORIES}
# Article categories that do not have a page of their own.
CAT_ALIAS = {
    "Holidays": "Seasonal & Holidays", "Seasonal": "Seasonal & Holidays",
    "Outdoor": "Outdoor & Garden", "Garden": "Outdoor & Garden",
    "Nursery": "Kids & Dorm Rooms", "Kids Room": "Kids & Dorm Rooms", "Dorm Decor": "Kids & Dorm Rooms",
    "DIY": "Decorating", "Decor": "Decorating", "Color Ideas": "Decorating", "Laundry Room": "Decorating",
}
NAV = ["living-room", "bedroom", "kitchen", "bathroom"]
ROOMS = [c[0] for c in CATEGORIES[:8]]
TOPICS = [c[0] for c in CATEGORIES[8:]]

BODY_START, BODY_END = "<!--body:start-->", "<!--body:end-->"

ICON_SEARCH = '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><line x1="16.2" y1="16.2" x2="21" y2="21"></line></svg>'
ICON_MENU = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg>'
ICON_CLOSE = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><line x1="5" y1="5" x2="19" y2="19"></line><line x1="19" y1="5" x2="5" y2="19"></line></svg>'
ACTIVE = ' class="is-active" aria-current="page"'
ARROW = '<span class="arrow" aria-hidden="true">&rarr;</span>'


def text(fragment):
    """HTML fragment to escaped element text."""
    return html.escape(html.unescape(re.sub(r"<[^>]+>", "", fragment)), quote=False)


def attr(fragment):
    """HTML fragment to escaped attribute value."""
    return html.escape(html.unescape(re.sub(r"<[^>]+>", "", fragment)), quote=True)


def category_slug(name):
    name = CAT_ALIAS.get(name, name)
    for slug, label, *_ in CATEGORIES:
        if label == name:
            return slug
    raise ValueError(f"Unknown category {name!r}: add it to CATEGORIES or CAT_ALIAS in scripts/theme/theme.py")


def long_date(iso):
    d = date.fromisoformat(iso)
    return f"{d:%B} {d.day}, {d.year}"


def _links(slugs, p, active):
    return "\n".join(
        f'          <li><a href="{p}{s}"{ACTIVE if s == active else ""}>{text(CAT_NAME[s])}</a></li>'
        for s in slugs)


def chips(p="", active=None):
    items = [("articles/", "All ideas")] + [(c[0], c[1]) for c in CATEGORIES]
    lis = "\n".join(
        f'        <li><a href="{p}{s}"{ACTIVE if s == active else ""}>{text(n)}</a></li>'
        for s, n in items)
    return f'<nav class="chip-bar" aria-label="Browse by room or topic">\n      <ul>\n{lis}\n      </ul>\n    </nav>'


def search_form(p="", field="q"):
    focus = " autofocus" if field == "q" else ""
    return f'''<form class="search-form" action="{p}search" method="get" role="search">
      <label for="{field}" class="visually-hidden">Search the site</label>
      <input id="{field}" type="search" name="q" placeholder="Try &ldquo;small bathroom&rdquo; or &ldquo;fall porch&rdquo;" autocomplete="off"{focus}>
      <button type="submit" class="btn-primary">Search</button>
    </form>'''


def page(title, description, main, path="", p="", active=None, image=None, og_type="website", schema=None, noindex=False, head=""):
    """Wrap page content in the shared head, header, mobile menu and footer.

    path is the page's clean URL path, p the relative prefix back to the site root.
    """
    url = f"{SITE}/{path}"
    og_image = f'\n  <meta property="og:image" content="{SITE}/{image}">' if image else ""
    ld_json = json.dumps(schema, ensure_ascii=False).replace("</", "<\\/")
    ld = f'\n  <script type="application/ld+json">{ld_json}</script>' if schema else ""
    seo = '<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{url}">'

    def on(key):
        return ACTIVE if key == active else ""

    nav = "\n".join(f'      <li><a href="{p}{s}"{on(s)}>{text(CAT_NAME[s])}</a></li>' for s in NAV)
    home = p or "./"
    mark = "<span>Sarah</span> Shahroz"
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <script async src="https://www.googletagmanager.com/gtm.js?id=GTM-KGNP77F4"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
  </script>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="p:domain_verify" content="af1dec66135345762a3ed52937049494"/>
  <script>document.documentElement.classList.add('js')</script>
  <title>{text(title)}</title>
  <meta name="description" content="{attr(description)}">
  {seo}
  <meta property="og:type" content="{og_type}">
  <meta property="og:site_name" content="Sarah Shahroz">
  <meta property="og:title" content="{attr(title)}">
  <meta property="og:description" content="{attr(description)}">
  <meta property="og:url" content="{url}">{og_image}
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" type="image/png" href="{p}images/brand/favicon.png">
  <link rel="apple-touch-icon" href="{p}images/brand/favicon-180.png">
  <link rel="preload" as="font" type="font/woff2" href="{p}fonts/playfair-normal-variable.woff2" crossorigin>
  <link rel="preload" as="font" type="font/woff2" href="{p}fonts/dmsans-normal-variable.woff2" crossorigin>
  <link rel="stylesheet" href="{p}css/theme.css?v={ASSET_VERSION}">
  <script defer src="{p}js/theme.js?v={ASSET_VERSION}"></script>{ld}{head}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <nav class="nav-row" aria-label="Primary">
    <a href="{home}" class="wordmark">{mark}</a>
    <ul class="nav-links">
      <li><a href="{home}"{on("home")}>Home</a></li>
{nav}
      <li><a href="{p}articles/"{on("articles/")}>All Ideas</a></li>
      <li><a href="{p}about"{on("about")}>About</a></li>
    </ul>
    <div class="nav-actions">
      <a href="{p}search" class="icon-btn" aria-label="Search the site">{ICON_SEARCH}</a>
      <button type="button" class="icon-btn hamburger" data-hamburger aria-label="Open menu" aria-expanded="false" aria-controls="mobile-drawer">{ICON_MENU}</button>
    </div>
  </nav>
</header>

<div class="mobile-drawer" id="mobile-drawer" data-drawer data-open="false">
  <div class="mobile-drawer-panel" role="dialog" aria-modal="true" aria-label="Site navigation">
    <div class="mobile-drawer-top">
      <span class="wordmark">{mark}</span>
      <button type="button" class="icon-btn" data-drawer-close aria-label="Close menu">{ICON_CLOSE}</button>
    </div>
    <div class="mobile-drawer-body">
      <p class="mobile-drawer-group">Rooms</p>
      <ul class="mobile-drawer-links">
{_links(ROOMS, p, active)}
      </ul>
      <p class="mobile-drawer-group">Topics</p>
      <ul class="mobile-drawer-links">
{_links(TOPICS, p, active)}
      </ul>
      <p class="mobile-drawer-group">Site</p>
      <ul class="mobile-drawer-links">
        <li><a href="{home}"{on("home")}>Home</a></li>
        <li><a href="{p}articles/"{on("articles/")}>All Ideas</a></li>
        <li><a href="{p}about"{on("about")}>About</a></li>
        <li><a href="{p}search"{on("search")}>Search</a></li>
      </ul>
    </div>
  </div>
</div>

<main id="main">
{main}
</main>

<footer class="site-footer">
  <div class="footer-inner">
    <div class="wrap-1240">
      <p class="footer-statement">A home that looks like <em>yours.</em></p>
      <p class="footer-support">Room ideas, styling tips and seasonal decorating guides to use in the home you already have.</p>
      <div class="footer-columns">
        <nav aria-label="Rooms">
          <p class="footer-col-head">Rooms</p>
          <ul>
{_links(ROOMS, p, None)}
          </ul>
        </nav>
        <nav aria-label="Topics">
          <p class="footer-col-head">Topics</p>
          <ul>
{_links(TOPICS, p, None)}
          </ul>
        </nav>
        <nav aria-label="Site">
          <p class="footer-col-head">Sarah Shahroz</p>
          <ul>
            <li><a href="{p}articles/">All ideas</a></li>
            <li><a href="{p}about">About Sarah</a></li>
            <li><a href="{p}search">Search</a></li>
            <li><a href="{p}disclosure">Affiliate disclosure</a></li>
          </ul>
        </nav>
      </div>
      <div class="footer-bottom">
        <p>&copy; {date.today().year} Sarah Shahroz. All rights reserved.</p>
        <p>As an Amazon Associate I earn from qualifying purchases.</p>
      </div>
    </div>
  </div>
</footer>
</body>
</html>
'''


# ---------- Articles ----------

def article_html(slug, meta, body):
    """Render one article. meta: title, dek, category, date, minutes. body: raw article HTML."""
    cat = category_slug(meta["category"])
    name = CAT_NAME[cat]
    hero = re.search(r'<img[^>]*src="([^"]+)"', body)
    hero = hero.group(1) if hero else None
    shown = re.sub(r"(<h[23]>)(\d+\.)(?=\s)", r'\1<span class="num">\2</span>', body.strip())
    title = html.unescape(meta["title"])
    schema = {
        "@context": "https://schema.org", "@type": "BlogPosting", "headline": title,
        "description": html.unescape(meta["dek"]), "datePublished": meta["date"],
        "mainEntityOfPage": f"{SITE}/{slug}",
        "author": {"@type": "Person", "name": "Sarah Shahroz", "url": f"{SITE}/about"},
    }
    if hero:
        schema["image"] = f"{SITE}/{hero}"
    record = json.dumps(meta, ensure_ascii=False).replace("--", "-\\u002d")
    main = f'''<!--article {record}-->
<section class="page-hero">
  <div class="wrap-1240">
    <p class="breadcrumb"><a href="articles/">Ideas</a> / <a href="{cat}">{text(name)}</a></p>
    <h1>{text(meta["title"])}</h1>
    <p class="lede">{text(meta["dek"])}</p>
    <p class="post-date"><time datetime="{meta["date"]}">{long_date(meta["date"])}</time> &middot; {meta["minutes"]} min read</p>
  </div>
</section>
<article class="section prose">
  <div class="wrap-1240">
{BODY_START}
{shown}
{BODY_END}
    <p class="post-footer-links"><a href="{cat}" class="btn-underline">More {text(name)} ideas {ARROW}</a> <a href="articles/" class="btn-underline">All ideas {ARROW}</a></p>
  </div>
</article>'''
    return page(f'{meta["title"]} | Sarah Shahroz', meta["dek"], main, path=slug, active=cat,
                image=hero, og_type="article", schema=schema)


def parse_article(source):
    """Return (meta, body) from an article page, or None when the page is not an article."""
    record = re.search(r"<!--article (\{.*?\})-->", source, re.S)
    if record:
        body = source.split(BODY_START, 1)[1].split(BODY_END, 1)[0]
        return json.loads(record.group(1)), re.sub(r'<span class="num">(\d+\.)</span>', r"\1", body).strip()
    # Pages from the first theme
    old = re.search(r'article-content">(.*)<p class="post-back">', source, re.S)
    if not old:
        return None
    day, minutes = re.search(r'post-meta">(\S+) &middot; (\d+) min read', source).groups()
    return {
        "title": re.search(r"<h1>(.*?)</h1>", source, re.S).group(1),
        "dek": re.search(r'post-dek">(.*?)</p>', source, re.S).group(1),
        "category": html.unescape(re.search(r'breadcrumb"><a[^>]*>Articles</a> / (.*?)</p>', source).group(1)),
        "date": day, "minutes": int(minutes),
    }, old.group(1).strip()


def write(path, content):
    full = os.path.join(ROOT, path)
    if os.path.exists(full) and open(full, encoding="utf-8").read() == content:
        return False
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    return True
