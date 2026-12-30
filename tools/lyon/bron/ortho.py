import rasterio,numpy as np,glob,cv2,json,functools
from pyproj import Transformer
from axe import S,N
from scipy.ndimage import gaussian_filter1d
X0,Y0=841700.0,6516900.0
_c=Transformer.from_crs(2154,3946,always_xy=True)
D='/home/claude/lyon5/ortho/'
IDX=[(rasterio.open(f).bounds,f) for f in sorted(glob.glob(D+'*.tif'))]
@functools.lru_cache(6)
def tile(k,q=1):
    with rasterio.open(IDX[k][1]) as r: return r.read([3,2,1],out_shape=(3,r.height//q,r.width//q)).transpose(1,2,0).copy()
def sample(x,z,q=1):
    "x,z locaux -> BGR"
    X,Y=_c.transform(x.ravel()+X0,Y0-z.ravel()); o=np.zeros((x.size,3),np.uint8); ok=np.zeros(x.size,bool)
    for k,(b,f) in enumerate(IDX):
        m=(X>=b.left)&(X<b.right)&(Y>=b.bottom)&(Y<b.top)
        if m.any():
            t=tile(k,q); h,w=t.shape[:2]; u=(X[m]-b.left)/(b.right-b.left)*w-.5; v=(b.top-Y[m])/(b.top-b.bottom)*h-.5
            u0=np.clip(np.floor(u).astype(int),0,w-2);v0=np.clip(np.floor(v).astype(int),0,h-2);fu=np.clip(u-u0,0,1)[:,None];fv=np.clip(v-v0,0,1)[:,None]
            o[m]=((t[v0,u0]*(1-fu)+t[v0,u0+1]*fu)*(1-fv)+(t[v0+1,u0]*(1-fu)+t[v0+1,u0+1]*fu)*fv).astype(np.uint8); ok|=m
    return o.reshape(*x.shape,3)
def lisse(ax,sig=6):
    P,d,_=ax; s=np.arange(0,d[-1],1.0); x=np.interp(s,d,P[:,0])-X0; z=Y0-np.interp(s,d,P[:,1]); x=gaussian_filter1d(x,sig,mode='nearest');z=gaussian_filter1d(z,sig,mode='nearest'); return s,x,z
AX={'S':lisse(S),'N':lisse(N)}
def frame(ax,s):
    S_,x,z=AX[ax] if isinstance(ax,str) else ax; X=np.interp(s,S_,x);Z=np.interp(s,S_,z);a=np.interp(s+1,S_,x)-np.interp(s-1,S_,x);b=np.interp(s+1,S_,z)-np.interp(s-1,S_,z);l=np.hypot(a,b);return X,Z,a/l,b/l
def bande(ax,s0,s1,l0,l1,res=.1,q=1):
    s=np.arange(s0,s1,res);l=np.arange(l0,l1,res);X,Z,tx,tz=frame(ax,s); return sample(X[None]-tz[None]*l[:,None],Z[None]+tx[None]*l[:,None],q)   # lignes = latéral (droite positive vers le bas)
