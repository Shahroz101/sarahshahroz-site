"""build_all.py prefix:slug ... : renames photos to match the content-module captions, copies the hero,
rewrites <prefix>_name_map.json, then runs build_v2.py. Run from the folder holding the *_content.py files."""
import json,re,os,sys,shutil,subprocess
sys.dont_write_bytecode=True
ROOT="/Users/shahrozburhan/Desktop/Websites/Sarah Shahroz"
def slugify(t): return re.sub(r'[^a-z0-9]+','-',t.lower()).strip('-')[:60].strip('-')
for spec in sys.argv[1:]:
    p,slug=spec.split(':')
    ns={}; exec(open(p+'_content.py').read(),ns)
    nm=json.load(open(p+'_name_map.json')); d=f"{ROOT}/images/articles/{slug}"
    new={}; used={'hero'}
    for _,g in ns['GROUPS']:
        for num,_,_,label in g:
            n=slugify(label)
            if n in used: n=f"{n}-{num}"
            used.add(n); new[str(num)]=n
    for k,v in nm.items(): os.rename(f"{d}/{v}.jpg",f"{d}/__{k}.jpg")
    for k,v in new.items(): os.rename(f"{d}/__{k}.jpg",f"{d}/{v}.jpg")
    json.dump(new,open(p+'_name_map.json','w'),indent=1)
    shutil.copy(f"{d}/{new[str(ns['HERO_IDEA'])]}.jpg",f"{d}/hero.jpg")
    r=subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'build_v2.py'),slug,p+'_content',p+'_parsed.json',p+'_name_map.json'],capture_output=True,text=True)
    print(r.stdout.strip() or r.stderr)
    h=open(f"{ROOT}/{slug}.html").read()
    imgs=re.findall(r'<img[^>]*src="([^"]+)"',h)
    print(' ',slug,'imgs',len(imgs),'missing',[i for i in imgs if not os.path.exists(f"{ROOT}/{i}")],'cards',h.count('product-card"'),'gtm','GTM-KGNP77F4' in h)
