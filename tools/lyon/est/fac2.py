from passe1 import *; from planche import get
import scipy.optimize as so
F=np.load(D+'fac1.npz'); R=json.load(open(D+'pano_droite.json'))
# plan de façade lissé : médiane glissante, sauts conservés
_m=F['m'].copy(); _m[(_m>39)|np.isnan(_m)]=34.45
def plan(s): return np.interp(s,F['s'],PL)
import scipy.ndimage as ndi
PL=ndi.median_filter(np.where((F['s']>=390)&(F['s']<426),_m,np.where(F['s']<380,_m,np.where((F['s']>470)&(F['s']<515),_m,np.where(F['s']<470,34.2,34.45)))),15,mode='nearest')
def ysol(s): 
    X,Z,tx,tz=frame(G,s); return sol(X-tz*31.5,Z+tx*31.5)
def pts(s,y):  # grille 3D du plan de façade
    X,Z,tx,tz=frame(G,s); l=plan(s); return X-tz*l,y,Z+tx*l
def ref(s0,s1,y1,res,y0=-.3):
    "façade vue du photomaillage, de face"
    s=np.arange(s0,s1,res); g=ysol(s); g=np.full(len(s),np.median(g)); h=np.arange(y0,y1,res); M=Mesh()
    for f in choisir(s0,s1,0,60):
        for q in load(f):
            v=q['v']; v[:,1]-=H0+GEO; c=v[q['i']].mean(1); a,l=sl(c[:,0],c[:,2]); M.add(q,(a>s0-1)&(a<s1+1)&(np.abs(l-plan(a))<2.2)&(c[:,1]-g[0]>-1))
    M.fin(); sc=o3d.t.geometry.RaycastingScene(nthreads=2); sc.add_triangles(o3d.core.Tensor(M.v.astype(np.float32)),o3d.core.Tensor(M.i.astype(np.uint32)))
    X,Z,tx,tz=frame(G,s); l=plan(s)-1.6; H,W=len(h),len(s); x=np.tile(X-tz*l,(H,1));z=np.tile(Z+tx*l,(H,1)); y=g[None]+h[::-1,None]; r=np.stack([x,y,z,np.tile(-tz,(H,1)),0*x,np.tile(tx,(H,1))],-1).reshape(-1,6).astype(np.float32)
    o=sc.cast_rays(o3d.core.Tensor(r)); t=o['t_hit'].numpy(); ok=t<5; ti=o['primitive_ids'].numpy()[ok].astype(int); b=o['primitive_uvs'].numpy()[ok]; tt=M.i[ti]; w=np.c_[1-b[:,0]-b[:,1],b[:,0],b[:,1]]; U=(M.uv[tt]*w[...,None]).sum(1); im=M.t[ti]; col=np.zeros((ok.sum(),3),np.uint8)
    for k in np.unique(im):
        m=im==k; I=cv2.imdecode(np.frombuffer(M.im[k],np.uint8),1); h_,w_=I.shape[:2]; col[m]=np.concatenate([cv2.remap(I,(U[m,0][a:a+30000,None]*w_-.5).astype(np.float32),(U[m,1][a:a+30000,None]*h_-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(-1,3) for a in range(0,m.sum(),30000)])
    out=np.zeros((H*W,3),np.uint8); out[np.flatnonzero(ok)]=col; return out.reshape(H,W,3),ok.reshape(H,W)
def cam0(o):  # x,y,z,cap,tangage,roulis (rad)
    g=float(sol(np.array([o['x']]),np.array([o['z']]))[0]); return np.array([o['x'],g+HC.get(o['col'][:4],2.6),o['z'],np.radians(o['az'] or 0),0.,0.])
HC={'9505':2.4}
def proj(c,x,y,z,W,H):
    dx=x-c[0];dy=y-c[1];dz=z-c[2]; ca,sa=np.cos(c[3]),np.sin(c[3])   # cap : 0 = nord (−z), 90 = est (+x)
    f=dx*sa-dz*ca; r=dx*ca+dz*sa; u=dy
    ct,st=np.cos(c[4]),np.sin(c[4]); f,u=f*ct+u*st,-f*st+u*ct; cr,sr=np.cos(c[5]),np.sin(c[5]); r,u=r*cr+u*sr,-r*sr+u*cr
    lon=np.arctan2(r,f); lat=np.arctan2(u,np.hypot(r,f)); return ((lon/(2*np.pi)+.5)%1)*W-.5,(.5-lat/np.pi)*H-.5
def rect(im,c,s0,s1,y1,res,y0=-.3):
    s=np.arange(s0,s1,res); g=np.median(ysol(s)); h=np.arange(y0,y1,res)[::-1]; x,_,z=pts(s,0); X=np.tile(x,(len(h),1));Z=np.tile(z,(len(h),1));Y=np.tile((g+h)[:,None],(1,len(s))); u,v=proj(c,X,Y,Z,im.shape[1],im.shape[0]); return cv2.remap(im,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR if im.shape[1]*0+1 else 0,borderMode=cv2.BORDER_WRAP)
if __name__=='__main__':
    s0,s1=575,625; A,_=ref(s0,s1,25,.04); L=[A]
    for col in('d2b8','b9db','9505'):
        c=[o for o in R if o['col'].startswith(col) and 14<o['l']<32 and abs(o['s']-600)<20]; print(col,len(c),[(round(o['s']),round(o['l'],1)) for o in c][:10]); 
        if c: o=min(c,key=lambda o:abs(o['s']-600)); L.append(rect(get(o,'hd'),cam0(o),s0,s1,25,.04))
    cv2.imwrite('/tmp/m.jpg',np.vstack(L),[1,85]); print(A.shape)
