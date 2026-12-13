"""prep3.py <prefix> <slug> <source.html> <yyyy/mm>
Like prep2.py but for sources WITH Amazon product grids. Photo files are found by the
figure's own src filename (numbering can skip); product images come from
Dwelling Dream Blog/uploads/affiliate/<slug>/<ASIN>.jpg and are resized to 480px q65
into images/articles/<slug>/products/. Writes <prefix>_parsed.json (with products),
<prefix>_name_map.json, contact sheets and <prefix>_text.txt (source text with product titles)."""
import re, json, os, subprocess, html, sys
from PIL import Image, ImageDraw
S=os.path.dirname(os.path.abspath(__file__))
prefix, slug, src, ym = sys.argv[1:5]
s=open(os.path.expanduser(src),encoding="utf-8").read()
UP="/Users/shahrozburhan/Desktop/Websites/Dwelling Dream Blog/uploads"
ROOT="/Users/shahrozburhan/Desktop/Websites/Sarah Shahroz"
OUT=f"{ROOT}/images/articles/{slug}"
def slugify(t): return re.sub(r'[^a-z0-9]+','-',html.unescape(t).lower()).strip('-')[:60].strip('-')
tok=re.compile(r'<figure[^>]*><img src="([^"]+)" alt="([^"]*)".*?pinterest.com/pin/(\d+)/?">Photo via Pinterest — ([^<]+)</a>.*?</figure>|<div class="dd-product-grid">(.*?)</div></div>\s*(?=<)',re.S)
parsed=[];names={};used=set()
for m in tok.finditer(s):
    if m.group(1):
        parsed.append({"num":len(parsed)+1,"image":m.group(1),"alt":html.unescape(m.group(2)),"pin":m.group(3),"products":[],"label":m.group(4)})
    elif parsed:
        for a,t in re.findall(r'amazon.com/dp/([A-Z0-9]+)\?.*?</a>',m.group(5)+'</div>',re.S) and [] or []: pass
        for card in re.findall(r'<div class="dd-product-card">(.*?)(?=<div class="dd-product-card">|$)',m.group(5)+'</div>',re.S):
            asin=re.search(r'amazon.com/dp/([A-Z0-9]+)',card).group(1)
            title=html.unescape(re.search(r'class="dd-product-title">([^<]+)<',card).group(1))
            parsed[-1]["products"].append([asin+".jpg",title])
for p in parsed:
    n=slugify(p["label"])
    if n in used or n=="hero": n=f"{n}-{p['num']}"
    used.add(n); names[str(p["num"])]=n
json.dump(parsed,open(f"{S}/{prefix}_parsed.json","w"),indent=1)
json.dump(names,open(f"{S}/{prefix}_name_map.json","w"),indent=1)
os.makedirs(f"{OUT}/products",exist_ok=True)
miss=0
for p in parsed:
    fn=os.path.basename(p["image"]); f=f"{UP}/blog/{ym}/{prefix}/{fn}"
    if not os.path.exists(f): print("MISSING photo",f); miss+=1; continue
    subprocess.run(["sips","-Z","1600","-s","format","jpeg","-s","formatOptions","78",f,"--out",f"{OUT}/{names[str(p['num'])]}.jpg"],capture_output=True)
    for af,_ in p["products"]:
        d=f"{OUT}/products/{af}"
        if os.path.exists(d): continue
        sf=f"{UP}/affiliate/{slug}/{af}"
        if not os.path.exists(sf): print("MISSING product",sf); miss+=1; continue
        subprocess.run(["sips","-Z","480","-s","format","jpeg","-s","formatOptions","65",sf,"--out",d],capture_output=True)
W,H,cols=300,420,6
for sh,a in enumerate(range(1,len(parsed)+1,12),1):
    idx=list(range(a,min(a+12,len(parsed)+1)))
    rows=(len(idx)+cols-1)//cols
    im=Image.new("RGB",(W*cols,H*rows),"white"); d=ImageDraw.Draw(im)
    for k,i in enumerate(idx):
        pth=f"{OUT}/{names[str(i)]}.jpg"
        if not os.path.exists(pth): continue
        p=Image.open(pth).convert("RGB"); p.thumbnail((W-8,H-8))
        x=(k%cols)*W;y=(k//cols)*H; im.paste(p,(x+4,y+4)); d.rectangle([x+4,y+4,x+50,y+34],fill="black"); d.text((x+10,y+10),str(i),fill="white")
    im.save(f"{S}/{prefix}_sheet{sh}.jpg",quality=68)
body=re.sub(r'<figure.*?</figure>','[FIG]',s,flags=re.S)
body=re.sub(r'<div class="dd-product-grid">.*?</div></div>',lambda m:'[PRODUCTS: '+' | '.join(html.unescape(t) for t in re.findall(r'dd-product-title">([^<]+)<',m.group(0)))+']',body,flags=re.S)
body=re.sub(r'<h2[^>]*>(?:<strong>)?(.*?)(?:</strong>)?</h2>',r'\n## \1\n',body)
body=re.sub(r'</li>','\n',body); body=re.sub(r'</p>','\n',body)
body=re.sub(r'<style.*?</style>','',body,flags=re.S); body=re.sub(r'<[^>]+>','',body)
open(f"{S}/{prefix}_text.txt","w").write(html.unescape(re.sub(r'\n{3,}','\n\n',body)))
print(prefix,len(parsed),"ideas;",sum(len(p['products']) for p in parsed),"products; missing",miss,"; sheets",(len(parsed)+11)//12)
