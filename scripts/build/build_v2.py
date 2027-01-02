"""Builds an article page in the lesson-first house style.

usage: build_v2.py <slug> <content_module> <parsed_json> <name_map_json>
content module defines: TITLE, DEK, HERO_IDEA, HERO_ALT, MINUTES, INTRO, RULES_HEADING,
RULES, GROUPS, MISTAKES_HEADING, MISTAKES, CLOSING and optionally RECIPES, PHOTO_OF,
PRODUCTS_OF, CATEGORY, DATE.

The page design comes from scripts/theme/theme.py. After building articles, run
scripts/theme/build_site.py to refresh the homepage, listings, search and card photos.
"""
import json, html, os, sys, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = "/Users/shahrozburhan/Desktop/Websites/Sarah Shahroz"

SLUG, MOD, PARSED, NAMEMAP = sys.argv[1:5]
C = importlib.import_module(MOD)

parsed = json.load(open(os.path.join(HERE, PARSED)))
name_map = json.load(open(os.path.join(HERE, NAMEMAP)))
ideas_by_num = {i + 1: it for i, it in enumerate([x for x in parsed if x.get("image")])}
N = len(ideas_by_num)
RECIPES = getattr(C, "RECIPES", {})
PHOTO_OF = getattr(C, "PHOTO_OF", {})
PRODUCTS_OF = getattr(C, "PRODUCTS_OF", {})
CATEGORY = getattr(C, "CATEGORY", "Entertaining")
DATE = getattr(C, "DATE", "2026-10-31")

def esc(t):
    return html.escape(t, quote=False)

def para(s):
    return f"<p>{esc(s)}</p>"

all_ideas = [idea for _, ideas in C.GROUPS for idea in ideas]
assert len(all_ideas) == N, (len(all_ideas), N)
assert {i[0] for i in all_ideas} == set(range(1, N + 1))
if RECIPES:
    assert set(RECIPES) == set(range(1, N + 1))

sections = []
pos = 0
for group_title, ideas in C.GROUPS:
    sections.append(f"<h2>{esc(group_title)}</h2>")
    for orig_num, title, paragraphs, label in ideas:
        pos += 1
        photo_num = PHOTO_OF.get(orig_num, orig_num)
        pin = ideas_by_num[photo_num]["pin"]
        fname = name_map[str(photo_num)]
        img_path = f"images/articles/{SLUG}/{fname}.jpg"
        assert os.path.exists(os.path.join(ROOT, img_path)), img_path
        prods = []
        for asin_file, p_alt in ideas_by_num[PRODUCTS_OF.get(orig_num, orig_num)]["products"]:
            asin = asin_file.replace(".jpg", "")
            prods.append(f'''      <div class="product-card">
        <img class="product-photo" src="images/articles/{SLUG}/products/{asin_file}" alt="{esc(p_alt)}" loading="lazy">
        <p class="product-title">{esc(p_alt)}</p>
        <a class="shop-cta" href="https://www.amazon.com/dp/{asin}?tag=dwellingdre0c-20" target="_blank" rel="nofollow sponsored noopener">Shop on Amazon</a>
      </div>''')
        recipe = ""
        if RECIPES:
            recipe = f'\n\n<p class="recipe-cta-wrap"><a class="recipe-cta" href="{RECIPES[orig_num]}" target="_blank" rel="noopener">View Recipe</a></p>'
        body = "\n\n".join(para(p) for p in paragraphs)
        grid = ('<div class="product-grid">\n' + chr(10).join(prods) + '\n    </div>') if prods else ""
        sections.append(f'''<h3>{pos}. {esc(title)}</h3>

{body}

<figure>
      <img src="{img_path}" alt="{esc(label)}" loading="lazy">
      <figcaption class="photo-credit"><a href="https://www.pinterest.com/pin/{pin}/" target="_blank" rel="nofollow noopener">Photo via Pinterest &mdash; {esc(label)}</a></figcaption>
    </figure>{recipe}

{grid}''')

def blocks_html(blocks):
    out=[]
    for b in blocks:
        if isinstance(b,str): out.append(para(b))
        else:
            kind,items=b
            li="\n".join((f"  <li><strong>{esc(x[0])}</strong> {esc(x[1])}</li>" if isinstance(x,tuple) else f"  <li>{esc(x)}</li>") for x in items)
            out.append(f"<{kind}>\n{li}\n</{kind}>")
    return "\n\n".join(out)
def sections_html(secs):
    out=[]
    for h,blocks in secs:
        out.append((f"<h2>{esc(h)}</h2>\n\n" if h else "")+blocks_html(blocks))
    return "\n\n".join(out)
TOP=getattr(C,"TOP",None); END=getattr(C,"END",None)
if TOP is None:
    rules_html = "<ul>\n" + "\n".join(f"  <li><strong>{esc(r)}</strong> {esc(x)}</li>" for r, x in C.RULES) + "\n</ul>"
    mistakes_html = "<ul>\n" + "\n".join(f"  <li><strong>{esc(m)}</strong> {esc(f)}</li>" for m, f in C.MISTAKES) + "\n</ul>"
hero_pin = ideas_by_num[C.HERO_IDEA]["pin"]

if TOP is None:
    top_block = f"<h2>{esc(C.RULES_HEADING)}</h2>\n\n{rules_html}\n\n"
    end_block = f"<h2>{esc(C.MISTAKES_HEADING)}</h2>\n\n{mistakes_html}\n\n<h2>Where to Start</h2>\n\n" + chr(10).join(para(p) + chr(10) for p in C.CLOSING)
else:
    top_block = (sections_html(TOP) + "\n\n") if TOP else ""
    end_block = sections_html(END or [])
body = f'''{chr(10).join(para(p) + chr(10) for p in C.INTRO)}
<figure>
      <img src="images/articles/{SLUG}/hero.jpg" alt="{esc(C.HERO_ALT)}" loading="lazy">
      <figcaption class="photo-credit"><a href="https://www.pinterest.com/pin/{hero_pin}/" target="_blank" rel="nofollow noopener">Photo via Pinterest &mdash; {esc(C.HERO_ALT)}</a></figcaption>
    </figure>

{top_block}{chr(10).join(sections)}

{end_block}'''

sys.path.insert(0, os.path.join(ROOT, "scripts", "theme"))
import theme

meta = {"title": esc(C.TITLE), "dek": C.DEK, "category": CATEGORY, "date": DATE, "minutes": C.MINUTES}
page = theme.article_html(SLUG, meta, body)

out = os.path.join(ROOT, f"{SLUG}.html")
open(out, "w", encoding="utf-8").write(page)
print("written:", out, "length:", len(page), "ideas:", pos)
