import json,math,numpy as np,cv2,sys,os
sys.argv=sys.argv
from tuile import *
from crawl import get
from concurrent.futures import ThreadPoolExecutor
_g=Transformer.from_crs(4979,2154,always_xy=True)
I='/home/claude/lyon/mesh/index.json'
def index():
    if os.path.exists(I): return json.load(open(I))
    d=json.load(open(get('pyramid/tileset.json'))); out=[]
    def w(n):
        c=n['content']['uri']
        if c.startswith('../Tile'):
            r=n['boundingVolume']['region']; p=[_g.transform(math.degrees(a),math.degrees(b),0) for a in(r[0],r[2]) for b in(r[1],r[3])]; xs=[q[0]-X0 for q in p]; zs=[-(q[1]-Y0) for q in p]
            if min(xs)<9000 and max(xs)>-9000 and min(zs)<9000 and max(zs)>-9000: out.append([c[3:].split('/')[0],min(xs),min(zs),max(xs),max(zs)])
        for k in n.get('children',[]): w(k)
    w(d['root']); json.dump(out,open(I,'w')); return out
def parts(tile,lvl,box=None):
    d=json.load(open(get(tile+'/tileset.json'))); o=[]
    def w(n,l):
        r=n['boundingVolume']['region']
        if box:
            p=[_g.transform(math.degrees(a),math.degrees(b),0) for a in(r[0],r[2]) for b in(r[1],r[3])]; xs=[q[0]-X0 for q in p]; zs=[-(q[1]-Y0) for q in p]
            if min(xs)>box[2] or max(xs)<box[0] or min(zs)>box[3] or max(zs)<box[1]: return
        k=n.get('children',[])
        if l==lvl or not k: o.append(tile+'/'+n['content']['uri']); return
        for c in k: w(c,l+1)
    w(d['root'],0); return o
def box(x0,z0,x1,z1,lvl):
    T=[t for t in index() if t[1]<x1 and t[3]>x0 and t[2]<z1 and t[4]>z0]
    with ThreadPoolExecutor(6) as ex: list(ex.map(lambda t:get(t[0]+'/tileset.json'),T))
    U=[u for t in T for u in parts(t[0],lvl,(x0,z0,x1,z1))]
    with ThreadPoolExecutor(6) as ex: list(ex.map(get,U))
    return U
def dump(U,out):
    os.makedirs(out,exist_ok=True); L=[]
    for k,u in enumerate(U):
        for q in load(u):
            n=len(L); q['v'][:,1]-=H0+GEO; q['v'].astype('<f4').tofile(f'{out}/{n}.v'); q['uv'].astype('<f4').tofile(f'{out}/{n}.u'); q['i'].astype('<u4').tofile(f'{out}/{n}.i')
            if q['img']: open(f'{out}/{n}.jpg','wb').write(q['img'])
            L.append(bool(q['img']))
    json.dump(L,open(out+'/l.json','w')); return len(L)
GEO=49.6
