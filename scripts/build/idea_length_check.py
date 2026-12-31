#!/usr/bin/env python3
"""List ideas under 45 words. Usage: python3 scripts/build/idea_length_check.py [slug ...]
An idea is the text between its <h3> and the next <figure>, <h3> or <h2>. Product-card text is excluded."""
import glob, html, json, os, re, sys
root = os.path.join(os.path.dirname(__file__), "..", "..")
slugs = sys.argv[1:] or [e["new_slug"] for e in json.load(open(os.path.join(root, "scripts/migrate/progress.json"))).values()]
total = 0
for s in slugs:
    t = open(os.path.join(root, s + ".html"), encoding="utf8").read()
    thin = [m.group(1) for m in re.finditer(r'<h3><span class="num">(\d+)\.</span>.*?</h3>(.*?)(?=<figure|<h3|<h2|<!--body:end-->)', t, re.S)
            if len(html.unescape(re.sub(r"<[^>]+>", " ", m.group(2))).split()) < 45]
    if thin:
        print(s, thin); total += len(thin)
print("thin ideas:", total)
