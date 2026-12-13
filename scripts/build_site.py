"""Build index.html from a template. Usage: python3 scripts/build_site.py scripts/site/template.html index.html"""
import json,sys
import os
d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'
t=open(sys.argv[1]).read()
D=open(d+'data/data.json').read().strip()
G=json.load(open(d+'data/geo.json'))
T=open(d+'data/tracker.json').read().strip()
def j(o,**k): return json.dumps(o,ensure_ascii=False,separators=(',',':'),**k)
out=t.replace('__DATA__',D).replace('__GEO__',open(d+'data/geo.json').read().strip()).replace('__TAL__',j(G['tal'])).replace('__H__',str(G['H'])).replace('__TRACKER__',T)
open(sys.argv[2],'w').write(out)
