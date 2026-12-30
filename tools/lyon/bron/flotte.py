# repère les morceaux qui flottent au-dessus du vide dans les fonds et le photomaillage
import sys,glob,os,numpy as np,open3d as o3d
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
def lire(f):
    b=open(f,'rb').read(); nv,ni=np.frombuffer(b,np.uint32,2); q=np.frombuffer(b,'<f4',6,8); p=np.frombuffer(b,np.uint16,nv*4,32).reshape(-1,4)[:,:3]/65535*q[3:]+q[:3]; dt=np.uint16 if nv<65536 else np.uint32; return b,nv,dt,p,np.frombuffer(b,dt,ni,32+nv*16).reshape(-1,3)
def comps(p,ix):
    _,inv=np.unique(np.round(p/.4).astype(np.int64),axis=0,return_inverse=True); t=inv.ravel()[ix]; n=t.max()+1
    k,l=cc(coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(n,n)),False); q=p[ix]; a=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2; L=l[t[:,0]]; return L,np.bincount(L,a,k),k
def flottants(p,ix,sc,eau=-2.65,amax=2500,gap=1.6):
    L,A,k=comps(p,ix); c=np.zeros(len(ix),bool); n=0
    for j in np.unique(L):
        if A[j]>amax: continue
        m=np.flatnonzero(L==j); v=p[ix[m]].reshape(-1,3); lo=v[v[:,1]<v[:,1].min()+.6]; o=lo[np.linspace(0,len(lo)-1,min(6,len(lo))).astype(int)]
        r=np.c_[o[:,0],o[:,1]-.25,o[:,2],np.tile([0,-1,0],(len(o),1))].astype(np.float32); d=sc.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy(); d=np.minimum(d,np.maximum(0,o[:,1]-eau)+(o[:,1]<eau)*0)
        if np.median(d)>gap: c[m]=True; n+=1
    return c,n
