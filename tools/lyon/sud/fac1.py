from passe1 import *
def scene(s0,s1):
    sc=o3d.t.geometry.RaycastingScene(nthreads=2)
    for c in range(int(s0//100),int((s1-1)//100)+1):
        z=np.load(D+f'b1/{c}.npz'); sc.add_triangles(o3d.core.Tensor(z['v'].astype(np.float32)),o3d.core.Tensor(z['i'].astype(np.uint32)))
    return sc
s=np.arange(335,1700,1.); X,Z,tx,tz=frame(G,s); sc=scene(335,1700); L0=17; y0=sol(X-tz*30,Z+tx*30)
lat=np.full((len(s),6),np.nan)
for j,h in enumerate((3,5,7,9,12,15)):
    r=np.c_[X-tz*L0,y0+h,Z+tx*L0,-tz,tz*0,tx].astype(np.float32); t=sc.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy(); lat[:,j]=np.where(t<80,t+L0,np.nan)
# hauteur de corniche au droit de la façade (max sur 0,5-3 m derrière)
m=np.nanmedian(lat[:,1:5],1); top=np.full(len(s),-9.)
for d in(.4,.9,1.6):
    l=np.nan_to_num(m,nan=60)+d; r=np.c_[X-tz*l,np.full(len(s),200.),Z+tx*l,s*0,s*0-1,s*0].astype(np.float32); t=sc.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy(); top=np.maximum(top,np.where(np.isfinite(t),200-t,-9))
np.savez(D+'fac1.npz',s=s,lat=lat,m=m,top=top,y0=y0)
p=None
for a in range(0,len(s),3):
    if np.isfinite(m[a]) and m[a]<60: print(int(s[a]),round(float(m[a]),1),[None if np.isnan(q) else round(float(q),1) for q in lat[a]],round(float(top[a]-y0[a]),1),end=' | ')
