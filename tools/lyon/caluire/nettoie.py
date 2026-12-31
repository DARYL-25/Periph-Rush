from bake import *
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
def propre(v,i,s0=None,s1=None,h0=None):
    n=len(v); g=coo_matrix((np.ones(len(i)*2),(np.r_[i[:,0],i[:,1]],np.r_[i[:,1],i[:,2]])),(n,n)); k,l=cc(g,False); t=l[i[:,0]]; p=v[i]; a=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2
    A=np.bincount(t,a,k); lo=np.full((k,3),1e9);hi=np.full((k,3),-1e9)
    for q in range(3): np.minimum.at(lo[:,q],l,v[:,q]);np.maximum.at(hi[:,q],l,v[:,q])
    d=np.linalg.norm(hi-lo,axis=1); base=lo[:,1]-sol((lo[:,0]+hi[:,0])/2,(lo[:,2]+hi[:,2])/2); fin=(hi[:,1]-lo[:,1])>3*np.maximum(hi[:,0]-lo[:,0],hi[:,2]-lo[:,2])
    jette=(d<6)|((base>3)&(A<160))|(fin&(A<120)); return i[~jette[t]],int(jette.sum())
if __name__=='__main__':
    for c in [282,283,284,285,295,296,297,298,299,300,301]:
        f=D+f'b1/{c}.npz'; z=dict(np.load(f)); 
        if not len(z['i']): continue
        i,n=propre(z['v'],z['i']); np.savez(f,v=z['v'],i=i); print(c,len(z['i']),len(i),n)
