from cw2 import leaves
from crawl import *
import json,collections,struct
u='Tile-103-161-1-1/tileset.json'; d=json.load(open(get(u))); C=collections.defaultdict(list)
def walk(n,l=0):
    C[l].append((n['geometricError'],(n.get('content')or{}).get('uri')))
    for k in n.get('children',[]): walk(k,l+1)
walk(d['root']); print({k:v for k,v in d['root'].items() if k not in('children',)})
for l,v in C.items(): print(l,len(v),v[:3])
for l in list(C)[:7]:
    f=get('Tile-103-161-1-1/'+C[l][0][1]); b=open(f,'rb').read(); h=struct.unpack('<6I',b[4:28]); o=28+sum(h[2:6]); print(l,C[l][0],len(b),b[:4],h, b[28:28+h[2]])
    g=b[o:]; jl=struct.unpack('<I',g[12:16])[0]; j=json.loads(g[20:20+jl]); 
    if l in(0,4): print({k:(v if len(str(v))<700 else str(v)[:700]) for k,v in j.items()})
    else: print([a['count'] for a in j['accessors']],j.get('extensionsUsed'),[i.get('mimeType') for i in j['images']])
