"""add.py prefix num 'sentence' : appends a sentence to the last paragraph of idea num in <prefix>_content.py"""
import sys,importlib,pprint
sys.path.insert(0,'.');sys.dont_write_bytecode=True
p,num,s=sys.argv[1],int(sys.argv[2]),sys.argv[3]
C=importlib.import_module(p+'_content'); G=C.GROUPS
for t,g in G:
    for i,(n,ti,ps,cap) in enumerate(g):
        if n==num: ps[-1]=ps[-1]+' '+s
src=open(p+'_content.py').read()
a=src.index('GROUPS = '); import re
m=re.search(r'\n(END|MISTAKES_HEADING) =',src[a:]); b=a+m.start()
open(p+'_content.py','w').write(src[:a]+'GROUPS = '+pprint.pformat(G,width=200)+'\n'+src[b:])
