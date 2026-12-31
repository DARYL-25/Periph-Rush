import sys; sys.path.insert(0,'/home/claude/lyfour')
from quai_mesh import monde
import numpy as np
OFF=0
r=np.load('/home/claude/lyon9/raster.npz'); H=r['haut'];S=r['sol']; x0,z0=float(r['x0']),float(r['z0'])
def ligne(A,s,ls,ds=2):
    a,b=np.meshgrid(np.arange(s-ds,s+ds+.1,.5),ls); X,Z=monde(a.ravel(),b.ravel()); v=A[((Z-z0)/.5).astype(int),((X-x0)/.5).astype(int)].reshape(a.shape).astype(float); v[v<-50]=np.nan
    import warnings; warnings.simplefilter('ignore'); return np.nanmedian(v,1)
