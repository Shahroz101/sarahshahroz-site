"""validate.py <prefix>... : checks <prefix>_content.py in the current folder (shape mix, max run, contractions, fluff, words, minutes)."""
import sys,importlib,re,json,collections
sys.path.insert(0,'.'); sys.dont_write_bytecode=True
for p in sys.argv[1:]:
    C=importlib.import_module(p+'_content')
    ideas=[i for _,g in C.GROUPS for i in g]
    n=len(json.load(open(p+'_parsed.json')))
    sh=[len(i[2]) for i in ideas]
    run=max(len(m.group(0)) for m in re.finditer(r'(.)\1*',''.join(map(str,sh))))
    txt=' '.join([C.TITLE,C.DEK]+C.INTRO+getattr(C,'CLOSING',[])+[a+' '+b for a,b in (getattr(C,'RULES',[])+getattr(C,'MISTAKES',[]))]+[h or '' for h,_ in (getattr(C,'TOP',[])+getattr(C,'END',[]))]+[i[1]+' '+' '.join(i[2])+' '+i[3] for i in ideas])
    apos=sorted(set(re.findall(r"\b\w+['’](?:t|re|ve|ll|d|m)\b|\b(?:it|that|there|here|what|let|he|she|who|where)['’]s\b",txt,re.I)))
    fluff=re.findall(r'\b(beautiful|stunning|gorgeous|perfect for any|elevate|vibes)\b',txt,re.I)
    w=len(txt.split())
    print(p,'ideas',len(ideas),'/',n,'ok' if sorted(i[0] for i in ideas)==list(range(1,n+1)) else 'BAD NUMS',dict(sorted(collections.Counter(sh).items())),'maxrun',run,'contractions',apos,'fluff',fluff,'words',w,'MINUTES',C.MINUTES)
