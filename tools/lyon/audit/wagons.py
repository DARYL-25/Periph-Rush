# dernière citerne de la voie de garage et bout de voie qui débordaient sur la bretelle X3 (sources gardées en *_avant.bin)
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
for n,x0,x1,z0,z1 in(('i52',672.4,679.6,3259.3,3276.),('i53',670.,682.,3261.8,3282.)):
    b=open(f'/home/claude/lyon2/{n}_avant.bin','rb').read(); nv,ni=[int(v) for v in np.frombuffer(b[:8],'<u4')]; f=np.frombuffer(b[8:32],'<f4'); o=32+nv*16; p=np.frombuffer(b[32:32+nv*8],'<u2').reshape(-1,4)[:,:3]/65535*f[3:]+f[:3]
    idx=np.frombuffer(b[o:],'<u2')[:ni].reshape(-1,3); _,w=np.unique(p.round(2),axis=0,return_inverse=True); w=w.ravel(); e=w[idx]; m=w.max()+1; k,l=cc(coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),(m,m)),directed=False); lv=l[w]
    a=np.full((k,3),1e9); c=-a; np.minimum.at(a,lv,p); np.maximum.at(c,lv,p); bad=(a[:,0]>x0)&(c[:,0]<x1)&(a[:,2]>z0)&(c[:,2]<z1); keep=~bad[l[e[:,0]]]; I=idx[keep].ravel(); r=b[o+ni*2:]
    open(f'/home/claude/lyon2/out/{n}.bin','wb').write(np.uint32([nv,len(I)]).tobytes()+b[8:o]+I.astype('<u2').tobytes()); print(n,bad.sum(),'morceaux',len(idx),keep.sum(),'reste octets',len(r))
