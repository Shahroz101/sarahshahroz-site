"""reshape.py prefix : re-chunks each idea's sentences into a random 2/3/4 paragraph plan (no run of 3 same), rewriting GROUPS in <prefix>_content.py."""
import sys,re,random,pprint,importlib
sys.path.insert(0,'.');sys.dont_write_bytecode=True
p=sys.argv[1]; C=importlib.import_module(p+'_content')
random.seed(hash(p)%1000)
ideas=[i for _,g in C.GROUPS for i in g]
def sents(i): return re.split(r'(?<=[.!?])\s+(?=[A-Z"])',' '.join(i[2]))
S=[sents(i) for i in ideas]
plan=[]
for n in S:
    opts=[k for k in (2,3,4) if k<=len(n)] or [len(n)]
    for _ in range(50):
        k=random.choice(opts)
        if len(plan)>=2 and plan[-1]==plan[-2]==k and len(opts)>1: continue
        break
    plan.append(k)
def chunk(n,k):
    out=[];idx=0
    for j in range(k):
        sz=round((len(n)-idx)/(k-j)); out.append(' '.join(n[idx:idx+sz])); idx+=sz
    return out
new=[]
c=0
for t,g in C.GROUPS:
    gi=[]
    for (num,title,_,cap) in g:
        gi.append((num,title,chunk(S[c],plan[c]),cap)); c+=1
    new.append((t,gi))
src=open(p+'_content.py').read()
a=src.index('GROUPS = ['); b=src.index('\nEND =') if '\nEND =' in src else len(src)
b=min(b, src.index('\nMISTAKES_HEADING') if '\nMISTAKES_HEADING' in src else b)
src=src[:a]+'GROUPS = '+pprint.pformat(new,width=200)+'\n'+src[b:]
open(p+'_content.py','w').write(src)
