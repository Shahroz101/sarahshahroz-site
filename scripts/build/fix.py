"""fix.py <prefix>... : breaks runs of 3 same-length ideas, sets MINUTES, reports 7-word overlaps with <prefix>_text.txt."""
import re,sys
sys.dont_write_bytecode=True
def load(p):
    ns={}; exec(open(p+'_content.py').read(),ns); return ns
for p in sys.argv[1:]:
    for _ in range(20):
        C=load(p); ideas=[i for _,g in C['GROUPS'] for i in g]; sh=[len(i[2]) for i in ideas]
        k=next((k for k in range(len(sh)-2) if sh[k]==sh[k+1]==sh[k+2]),None)
        if k is None: break
        src=open(p+'_content.py').read(); done=False
        for j in (k+1,k,k+2):
            ps=ideas[j][2]
            if len(ps)>=3:
                new,n=re.subn(re.escape(f'"{ps[-2]}",')+r'\s+'+re.escape(f'"{ps[-1]}",'),lambda m:f'"{ps[-2]} {ps[-1]}",',src,1)
            else:
                para=next((x for x in ps if len(re.split(r'(?<=\.) ',x))>1),None)
                if not para: continue
                a,b=re.split(r'(?<=\.) ',para,1)
                new,n=src.replace(f'"{para}",',f'"{a}",\n      "{b}",',1),1
            if n and new!=src: open(p+'_content.py','w').write(new); done=True; print(p,'adjusted idea',j+1); break
        if not done: print('could not fix',p,k+1); break
    C=load(p); ideas=[i for _,g in C['GROUPS'] for i in g]
    txt=' '.join([C['TITLE'],C['DEK']]+C['INTRO']+C.get('CLOSING',[])+[a+' '+b for a,b in (C.get('RULES',[])+C.get('MISTAKES',[]))]+[i[1]+' '+' '.join(i[2]) for i in ideas])
    m=max(3,round(len(txt.split())/210))
    s=open(p+'_content.py').read(); open(p+'_content.py','w').write(re.sub(r'MINUTES = \d+',f'MINUTES = {m}',s))
    norm=lambda t:re.findall(r"[a-z0-9]+",t.lower())
    sw=norm(open(p+'_text.txt').read()); G={tuple(sw[i:i+7]) for i in range(len(sw)-6)}
    w=norm(txt); hits=[' '.join(w[i:i+7]) for i in range(len(w)-6) if tuple(w[i:i+7]) in G]
    print(p,'7-word overlaps:',len(hits),hits[:6])
