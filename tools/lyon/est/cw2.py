import json,math,collections
from crawl import *
from pyproj import Transformer
import numpy as np
inv=Transformer.from_crs(2154,4326,always_xy=True)
# boite pilote (L93)
def rad(x,y): a=inv.transform(x,y); return math.radians(a[0]),math.radians(a[1])
a=rad(840700,6515200); b=rad(842900,6518300)
Q=(min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1]))
d=json.load(open(get('pyramid/tileset.json')))
C=collections.Counter(); leaves=[]
def walk(n,l=0):
    r=n['boundingVolume'].get('region')
    if r and (r[2]<Q[0] or r[0]>Q[2] or r[3]<Q[1] or r[1]>Q[3]): return
    c=(n.get('content') or {}).get('uri') or (n.get('content') or {}).get('url')
    C[(round(n['geometricError'],2),l,(c or '').split('.')[-1])]+=1
    for k in n.get('children',[]): walk(k,l+1)
    if not n.get('children'): leaves.append((n['geometricError'],c,r))
walk(d['root'])
for k,v in sorted(C.items(),reverse=True): print(k,v)
print(leaves[:3],len(leaves))
