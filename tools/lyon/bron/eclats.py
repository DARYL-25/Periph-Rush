import numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
def eclats(p,ix,cut,amin=500.):
    "marque aussi les petits morceaux isolés"
    j=np.flatnonzero(~cut)
    if not len(j): return cut
    _,inv=np.unique(np.round(p/.4).astype(np.int64),axis=0,return_inverse=True); t=inv.ravel()[ix[j]]; n=t.max()+1; g=coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(n,n)); k,l=cc(g,False); q=p[ix[j]]; a=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2; L=l[t[:,0]]; A=np.bincount(L,a,k); c=cut.copy(); c[j[A[L]<amin]]=True; return c
