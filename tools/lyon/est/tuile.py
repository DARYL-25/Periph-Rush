import json,struct,numpy as np,os
from crawl import get
from pyproj import Transformer
X0,Y0,H0=841700.0,6516900.0,165.0
_t=Transformer.from_crs(4978,4979,always_xy=True); _u=Transformer.from_crs(4979,2154,always_xy=True)
CT={5123:np.uint16,5126:np.float32,5125:np.uint32}
def load(u):
    b=open(get(u),'rb').read(); h=struct.unpack('<5I',b[8:28]); 
    o=28+sum(h[1:5]); g=b[o:]; jl=struct.unpack('<I',g[12:16])[0]; j=json.loads(g[20:20+jl]); B=g[20+jl:]
    def bv(k): v=j['bufferViews'][k]; return B[v['byteOffset']:v['byteOffset']+v['byteLength']]
    def acc(k):
        a=j['accessors'][k]; n={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; r=np.frombuffer(bv(a['bufferView']),CT[a['componentType']],a['count']*n,a.get('byteOffset',0)); return r.reshape(-1,n) if n>1 else r
    out=[]; c=np.array(j['extensions']['CESIUM_RTC']['center'])
    for m in j['meshes'].values():
        for p in m['primitives']:
            P=acc(p['attributes']['POSITION']).astype(float)
            # noeud Y_UP : (x,y,z)->(x,z,-y) puis 3D Tiles remet Z-up => identité
            E=P+c
            lo,la,he=_t.transform(E[:,0],E[:,1],E[:,2]); x,y=_u.transform(lo,la,he)[:2]
            mat=j['materials'][p['material']]['values'].get('diffuse'); im=None
            if isinstance(mat,str): s=j['images'][j['textures'][mat]['source']]; im=bv(s['extensions']['KHR_binary_glTF']['bufferView'])
            out.append(dict(v=np.c_[x-X0,he,-(y-Y0)],uv=acc(p['attributes']['TEXCOORD_0']),i=acc(p['indices']).astype(np.uint32).reshape(-1,3),img=im))
    return out
if __name__=='__main__':
    for q in load('Tile-103-161-1-1/u-00000.b3dm'): print(q['v'].min(0),q['v'].max(0),q['uv'].min(0),q['uv'].max(0),len(q['i']))
