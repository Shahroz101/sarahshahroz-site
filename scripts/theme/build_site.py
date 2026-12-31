#!/usr/bin/env python3
"""Re-render the whole site in the current theme.

Run after adding or editing an article, or after changing theme.py:
    python3 scripts/theme/build_site.py

Rebuilds every article page, the homepage, articles/index.html, the category
pages, search, about, disclosure, 404 and search-index.json, and creates any
missing card photos in images/thumbs/. Article writing is never changed.
"""
import glob
import html
import json
import os
import re
from datetime import date

from PIL import Image, ImageOps

import theme as t
from theme import ARROW, CATEGORIES, CAT_NAME, ROOT, SITE, attr, chips, text

HERO = "cozy-bedroom-ideas-you-never-want-to-leave"
ABOUT_PHOTO = "spring-console-table-ideas"
FAVORITES = [
    "ways-to-make-a-living-room-feel-more-expensive",
    "ways-to-make-a-small-bathroom-feel-bigger",
    "kitchen-counter-styling-ideas-that-still-function",
    "small-dining-room-ideas-that-make-every-seat-count",
    "ways-to-decorate-an-entryway-table",
]


def load():
    articles = []
    for path in glob.glob(os.path.join(ROOT, "*.html")):
        parsed = t.parse_article(open(path, encoding="utf-8").read())
        if not parsed:
            continue
        meta, body = parsed
        img = re.search(r'<img[^>]*src="([^"]+)"[^>]*?alt="([^"]*)"', body)
        articles.append({**meta, "slug": os.path.basename(path)[:-5], "body": body,
                         "hero": img.group(1), "alt": img.group(2),
                         "cat": t.category_slug(meta["category"])})
    articles.sort(key=lambda a: a["slug"])
    articles.sort(key=lambda a: a["date"], reverse=True)
    return articles


def thumb(a, large=False):
    """Card photo path, created from the article's lead photo when missing or stale."""
    rel = f'images/thumbs/{a["slug"]}{"-lg" if large else ""}.jpg'
    out, src = os.path.join(ROOT, rel), os.path.join(ROOT, a["hero"])
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        width = 1200 if large else 640
        if im.width > width:
            im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        im.save(out, quality=80 if large else 74, optimize=True, progressive=True)
    return rel


def photo(a, p="", large=False, lazy=True):
    load_attr = 'loading="lazy"' if lazy else 'fetchpriority="high"'
    return f'<img src="{p}{thumb(a, large)}" alt="{attr(a["alt"])}" {load_attr} decoding="async">'


def photo_link(a, p="", large=False):
    return (f'<a href="{p}{a["slug"]}" class="photo-link" tabindex="-1" aria-hidden="true">'
            f'<div class="photo-slot photo-slot--img">{photo(a, p, large)}</div></a>')


def cat_link(a, p=""):
    return f'<a class="cat-link" href="{p}{a["cat"]}">{text(CAT_NAME[a["cat"]])}</a>'


def meta_row(a, p=""):
    return (f'<div class="post-meta-row">{cat_link(a, p)}<span class="divider" aria-hidden="true">/</span>'
            f'<span class="time">{a["minutes"]} min read</span></div>')


def card(a, p=""):
    return f'''      <article class="compact-card">
        {photo_link(a, p)}
        <div>
          {meta_row(a, p)}
          <h3><a href="{p}{a["slug"]}">{text(a["title"])}</a></h3>
          <p class="excerpt">{text(a["dek"])}</p>
        </div>
      </article>'''


def cards(items, p=""):
    return "\n".join(card(a, p) for a in items)


def section_head(eyebrow, title, subhead, link, label, id_):
    return f'''<div class="section-head">
        <div>
          <p class="eyebrow">{eyebrow}</p>
          <h2 id="{id_}">{title}</h2>
          <p class="subhead">{subhead}</p>
        </div>
        <a href="{link}" class="btn-underline">{label} {ARROW}</a>
      </div>'''


def about_block(by, tag, more=""):
    return f'''<section id="about" class="section about" aria-labelledby="about-title">
  <div class="wrap-1240 about-grid">
    <div class="about-portrait reveal">
      <div class="photo-slot">{photo(by[ABOUT_PHOTO], large=True)}</div>
      <span class="handwritten-accent" aria-hidden="true">feels like home &hearts;</span>
    </div>
    <div class="reveal">
      <p class="eyebrow">Meet Sarah</p>
      <{tag} id="about-title" class="about-heading">Decorate the home you have, one corner at a time.</{tag}>
      <div class="about-copy">
        <p>Hi, I am Sarah, and I write about home decor for people who want useful advice along with the pretty pictures.</p>
        <p>You will find room makeovers, seasonal decorating guides and small-space fixes here, each with the sizes, placement and upkeep notes that make an idea work.</p>
        <p>Pick one idea, try it this weekend, and keep what suits your home.</p>
      </div>{more}
    </div>
  </div>
</section>'''


def home(articles, by):
    counts = {c[0]: sum(a["cat"] == c[0] for a in articles) for c in CATEGORIES}
    tiles = "\n".join(f'''        <a href="{slug}" class="room-tile">{photo(by[cover])}<span class="label"><strong>{text(name)}</strong><span>{counts[slug]} guides</span></span></a>'''
                      for slug, name, _, cover in CATEGORIES)
    today = date.today().isoformat()
    recent = [a for a in articles if a["date"] <= today and a["slug"] not in FAVORITES]
    first, latest = recent[0], recent[1:6]
    shown = {a["slug"] for a in [first, *latest]}
    seasonal = [a for a in recent if a["cat"] == "seasonal-holidays" and a["slug"] not in shown][:4]
    top, rest = by[FAVORITES[0]], [by[s] for s in FAVORITES[1:]]
    grid = "\n".join(f'''        <article class="top-grid-card">
          {photo_link(a)}
          <div class="row">
            <span class="numeral" aria-hidden="true">{n:02d}</span>
            <div>
              <div class="category">{cat_link(a)}</div>
              <h3><a href="{a["slug"]}">{text(a["title"])}</a></h3>
              <p class="time">{a["minutes"]} min read</p>
            </div>
          </div>
        </article>''' for n, a in enumerate(rest, 2))
    main = f'''<section class="hero" aria-labelledby="hero-title">
  <div class="wrap-1360 hero-grid">
    <div class="reveal">
      <p class="eyebrow">Home Decor <span class="dot">&bull;</span> Styling <span class="dot">&bull;</span> Seasonal Ideas</p>
      <h1 id="hero-title">Pretty ideas for a home you <em>love living in.</em></h1>
      <p class="hero-lede">I am Sarah. I write room-by-room decorating guides, styling tips and small-space solutions you can use in a real home, on a real budget.</p>
      <div class="hero-ctas">
        <a href="articles/" class="btn-primary">Explore all ideas {ARROW}</a>
        <a href="#rooms" class="btn-text">Browse by room</a>
      </div>
      <p class="hero-stats"><span><strong>{len(articles)}</strong> guides</span><span><strong>{len(CATEGORIES)}</strong> rooms &amp; topics</span></p>
    </div>
    <div class="hero-image reveal">
      <div class="deco-circle" aria-hidden="true"></div>
      <div class="deco-rect" aria-hidden="true"></div>
      <div class="photo-slot">{photo(by[HERO], large=True, lazy=False)}</div>
    </div>
  </div>
</section>

<section id="rooms" class="section rooms" aria-labelledby="rooms-title">
  <div class="wrap-1360">
      {section_head("Browse by room", "Where would you like to start?", "Every guide, sorted by the space it belongs to.", "articles/", "See everything", "rooms-title")}
      <div class="room-grid">
{tiles}
        <a href="articles/" class="room-tile room-tile--all"><span class="label"><strong>Every idea, newest first</strong><span>Browse all {len(articles)}</span></span></a>
      </div>
  </div>
</section>

<section id="latest" class="section latest" aria-labelledby="latest-title">
  <div class="wrap-1360">
      {section_head("From the blog", "Latest decorating ideas", "The newest guides, ready to read and try.", "articles/", "View all posts", "latest-title")}
      <div class="latest-body">
        <article class="featured-card reveal">
          {photo_link(first, large=True)}
          <div>
            {meta_row(first)}
            <h3><a href="{first["slug"]}">{text(first["title"])}</a></h3>
            <p class="excerpt">{text(first["dek"])}</p>
            <p class="date">{t.long_date(first["date"])}</p>
          </div>
        </article>
        <div class="compact-list">
{cards(latest)}
        </div>
      </div>
  </div>
</section>

<section id="favorites" class="section favorites" aria-labelledby="top-title">
  <div class="wrap-1240">
      <div class="favorites-head reveal">
        <p class="eyebrow">Good places to begin</p>
        <h2 id="top-title">Five guides worth saving</h2>
        <p class="subhead">Practical ideas for the rooms you use most, in any season.</p>
      </div>
      <article class="top-featured reveal">
        {photo_link(top, large=True)}
        <div>
          <span class="numeral" aria-hidden="true">01</span>
          <div class="category">{cat_link(top)}</div>
          <h3><a href="{top["slug"]}">{text(top["title"])}</a></h3>
          <p class="excerpt">{text(top["dek"])}</p>
          <a href="{top["slug"]}" class="btn-underline">Read the post {ARROW}</a>
        </div>
      </article>
      <div class="top-grid">
{grid}
      </div>
  </div>
</section>

<section id="seasonal" class="section seasonal" aria-labelledby="seasonal-title">
  <div class="wrap-1360">
      {section_head("In season", "Decorating for right now", "Seasonal and holiday ideas to enjoy while the moment lasts.", "seasonal-holidays", "All seasonal ideas", "seasonal-title")}
      <div class="season-grid">
{cards(seasonal)}
      </div>
  </div>
</section>

{about_block(by, "h2", f"""
      <a href="about" class="btn-underline">More about Sarah {ARROW}</a>""")}

<section class="cta-band" aria-labelledby="cta-title">
  <div class="wrap-1100">
    <h2 id="cta-title">Looking for something specific?</h2>
    <p>Search by room, color, style or season, or browse every guide from newest to oldest.</p>
    <div class="actions">
      <a href="search" class="btn-primary">Search the site {ARROW}</a>
      <a href="articles/" class="btn-secondary">Browse all ideas</a>
    </div>
  </div>
</section>'''
    schema = {"@context": "https://schema.org", "@type": "WebSite", "name": "Sarah Shahroz", "url": f"{SITE}/",
              "potentialAction": {"@type": "SearchAction", "target": f"{SITE}/search?q={{search_term_string}}",
                                  "query-input": "required name=search_term_string"}}
    return t.page("Sarah Shahroz | A Home Decor Blog",
                  "Room-by-room decorating guides, styling tips, small-space solutions and seasonal ideas from Sarah Shahroz.",
                  main, active="home", image=thumb(by[HERO], True), schema=schema)


def page_hero(eyebrow, title, lede, extra=""):
    eb = f'<p class="eyebrow">{eyebrow}</p>\n    ' if eyebrow else ""
    return f'''<section class="page-hero">
  <div class="wrap-1240">
    {eb}<h1>{title}</h1>
    <p class="lede">{lede}</p>
    {extra}
  </div>
</section>'''


def listing(items, p=""):
    return f'''<section class="section latest">
  <div class="wrap-1360">
    <div class="blog-grid" style="margin-top:0">
{cards(items, p)}
    </div>
  </div>
</section>'''


def archive(articles):
    lede = "Every decorating guide on the site, newest first. Pick a room or topic to narrow it down."
    return t.page("All Decorating Ideas | Sarah Shahroz", lede,
                  page_hero(f"{len(articles)} guides", "All ideas", lede, chips("../", "articles/")) + listing(articles, "../"),
                  path="articles/", p="../", active="articles/", image=articles[0]["hero"])


def category(slug, name, desc, cover, articles, by):
    items = [a for a in articles if a["cat"] == slug]
    title = f"{name} Ideas"
    return t.page(f"{title} | Sarah Shahroz", f"{desc} {len(items)} guides from Sarah Shahroz.",
                  page_hero(f"{len(items)} guides", f"{text(name)} ideas", text(desc), chips(active=slug)) + listing(items),
                  path=slug, active=slug, image=by[cover]["hero"])


def search_page():
    main = page_hero("Search", "Find an idea", "Search every guide by room, color, style or season.", t.search_form()) + f'''
<section class="section latest" data-search-page data-index="search-index.json">
  <div class="wrap-1360">
    <p class="search-status" data-search-status aria-live="polite">Start typing, or try one of the rooms below.</p>
    <div class="blog-grid" data-search-results></div>
    <noscript><p class="search-status">Search needs JavaScript. You can browse by room instead.</p></noscript>
    {chips()}
  </div>
</section>'''
    return t.page("Search | Sarah Shahroz", "Search every decorating guide on the site.", main, path="search", active="search", noindex=True)


def about_page(by):
    rooms = "\n".join(f'      <li><a href="{c[0]}">{text(c[1])}</a></li>' for c in CATEGORIES)
    main = about_block(by, "h1") + f'''
<section class="section prose">
  <div class="wrap-1240">
    <h2 style="margin-top:0">What you will find here</h2>
    <p>Decorating guides sorted by room and topic. Most are numbered lists you can skim in a few minutes and act on over a weekend.</p>
    <ul class="link-columns">
{rooms}
    </ul>
    <h2>Photos and product links</h2>
    <p>Many of the photos are inspiration images found on Pinterest, and those are credited with a link to the pin. Some guides also include Amazon product links, which are explained on the <a href="disclosure">disclosure page</a>.</p>
  </div>
</section>'''
    return t.page("About Sarah | Sarah Shahroz", "Meet Sarah Shahroz and see what this home decor blog covers.", main,
                  path="about", active="about", image=thumb(by[ABOUT_PHOTO], True))


def disclosure_page():
    main = page_hero("", "Affiliate disclosure", "How product links work on this site.") + '''
<section class="section prose">
  <div class="wrap-1240">
    <p><strong>As an Amazon Associate I earn from qualifying purchases.</strong></p>
    <p>Some articles link to products on Amazon. If you follow one of those links and buy something, Amazon may pay this site a small commission. It does not change the price you pay.</p>
    <h2>How to spot these links</h2>
    <p>They appear on product cards with a button that says &ldquo;Shop on Amazon.&rdquo;</p>
  </div>
</section>'''
    return t.page("Affiliate Disclosure | Sarah Shahroz", "How Amazon affiliate links work on sarahshahroz.com.", main, path="disclosure")


def not_found(by):
    main = page_hero("404", "This page is not here.", "It may have moved, or the link had a typo. Search for it, or pick a room below.",
                     t.search_form("/", "q404")) + f'''
<section class="section latest">
  <div class="wrap-1360">
    {chips("/")}
    <div class="blog-grid">
{cards([by[s] for s in FAVORITES[:4]], "/")}
    </div>
  </div>
</section>'''
    return t.page("Page Not Found | Sarah Shahroz", "This page could not be found.", main, p="/", noindex=True)


def main():
    articles = load()
    by = {a["slug"]: a for a in articles}
    reserved = {c[0] for c in CATEGORIES} | {"index", "search", "about", "disclosure", "404"}
    assert not reserved & by.keys(), f"Article slugs clash with site pages: {reserved & by.keys()}"

    pages = {f'{a["slug"]}.html': t.article_html(a["slug"], {k: a[k] for k in ("title", "dek", "category", "date", "minutes")}, a["body"])
             for a in articles}
    pages.update({f"{c[0]}.html": category(*c, articles, by) for c in CATEGORIES})
    pages["index.html"] = home(articles, by)
    pages["articles/index.html"] = archive(articles)
    pages["search.html"] = search_page()
    pages["about.html"] = about_page(by)
    pages["disclosure.html"] = disclosure_page()
    pages["404.html"] = not_found(by)
    pages["search-index.json"] = json.dumps([
        {"s": a["slug"], "t": html.unescape(a["title"]), "e": html.unescape(a["dek"]), "c": CAT_NAME[a["cat"]],
         "cs": a["cat"], "r": f'{a["minutes"]} min read', "i": thumb(a)} for a in articles], ensure_ascii=False, separators=(",", ":"))
    changed = [path for path, content in pages.items() if t.write(path, content)]
    print(f"{len(articles)} articles, {len(pages)} files checked, {len(changed)} updated")


if __name__ == "__main__":
    main()
