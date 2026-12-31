# points LiDAR (toutes classes) autour de l'axe, s 35000 → 35793, en repère (s,l,y) : tabliers et bâtiment de Perrache
import laspy,glob,numpy as np
from tab10 import G,D
from ortho import frame
from pyproj import Transformer
from scipy.spatial import cKDTree
tr=Transformer.from_crs(3946,2154,always_xy=True); import json,re; A_=np.array(json.loads(re.search(r'LY_AXE = (.*?);',open('/home/claude/periph-rush/js/lyon-data.js').read())[1])).reshape(-1,2); G=(np.arange(0,400,2.),A_[:200,0],A_[:200,1]); q=np.arange(-30,160); X,Z,tx,tz=frame(G,np.clip(q,1,300).astype(float)); X=X+tx*np.minimum(q-1,0); Z=Z+tz*np.minimum(q-1,0); K=cKDTree(np.c_[X,Z]); O=[]
for f in sorted(glob.glob(D+'laz/*.laz')):
    with laspy.open(f) as F:
        h=F.header; m0=np.array([(h.mins[0]+h.maxs[0])/2,(h.mins[1]+h.maxs[1])/2]); g=np.array([[a,b] for a in np.linspace(h.mins[0],h.maxs[0],4) for b in np.linspace(h.mins[1],h.maxs[1],4)]); t=np.c_[tr.transform(g[:,0],g[:,1])]; M=np.linalg.lstsq(np.c_[g-m0,np.ones(16)],t,rcond=None)[0]
        c=t-[841700,0]; 
        if c[:,0].min()>X.max()+80 or c[:,0].max()<X.min()-80 or (6516900-c[:,1]).min()>Z.max()+80 or (6516900-c[:,1]).max()<Z.min()-80: continue
        for p in F.chunk_iterator(3_000_000):
            w=np.c_[np.asarray(p.x)-m0[0],np.asarray(p.y)-m0[1],np.ones(len(p))]@M; x=w[:,0]-841700; z=6516900-w[:,1]; k=(x>X.min()-80)&(x<X.max()+80)&(z>Z.min()-80)&(z<Z.max()+80)
            if not k.any(): continue
            x=x[k];z=z[k]; d,i=K.query(np.c_[x,z],distance_upper_bound=80,workers=-1); o=np.isfinite(d); i=i[o]; l=-(x[o]-X[i])*tz[i]+(z[o]-Z[i])*tx[i]; s=q[i]+(x[o]-X[i])*tx[i]+(z[o]-Z[i])*tz[i]; O.append(np.c_[s,l,np.asarray(p.z)[k][o]-165,np.asarray(p.classification)[k][o]].astype('f4'))
O=np.concatenate(O); np.save(D+'pts_deb.npy',O); print(O.shape,np.unique(O[:,3],return_counts=True))
