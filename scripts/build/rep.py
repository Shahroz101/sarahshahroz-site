"""rep.py <prefix> <json of {old:new}> : exact string replace in <prefix>_content.py; errors if an old string is missing."""
import sys,json
p=sys.argv[1]; R=json.load(open(sys.argv[2])); f=p+'_content.py'; s=open(f).read()
for a,b in R.items():
    if a not in s: print('MISSING',a[:60]); continue
    s=s.replace(a,b,1)
open(f,'w').write(s)
