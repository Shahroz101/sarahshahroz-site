"""overlap.py <prefix>: lists each content sentence that shares a 7-word window with <prefix>_text.txt"""
import re,sys
sys.dont_write_bytecode=True
p=sys.argv[1]; ns={}; exec(open(p+'_content.py').read(),ns)
norm=lambda t:re.findall(r"[a-z0-9]+",t.lower())
sw=norm(open(p+'_text.txt').read()); G={tuple(sw[i:i+7]) for i in range(len(sw)-6)}
sents=[ns['TITLE'],ns['DEK']]+ns['INTRO']+ns['CLOSING']+[a+' '+b for a,b in ns['RULES']+ns['MISTAKES']]
for _,g in ns['GROUPS']:
    for i in g: sents+=i[2]
for s in sents:
    for x in re.split(r'(?<=[.!?]) ',s):
        w=norm(x)
        if any(tuple(w[i:i+7]) in G for i in range(len(w)-6)): print('-',x)
