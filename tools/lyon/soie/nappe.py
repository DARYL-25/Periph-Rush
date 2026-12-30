# surface vue du ciel (photomaillage) dans le repère de la route, pour les bretelles et ponts
from passe1 import *; import gc
s=np.arange(17900,21101,1.); l=np.arange(-32,62.01,.5); out=np.full((len(s),len(l)),np.nan,np.float32)
for a in range(0,len(s),200):
    k=slice(a,min(a+200,len(s))); sc=o3d.t.geometry.RaycastingScene(nthreads=2)
    for f in choisir(float(s[k][0]),float(s[k][-1])+1,0,64):
        for q in load(f): sc.add_triangles(o3d.core.Tensor(q['v'].astype(np.float32)),o3d.core.Tensor(q['i']))
    X,Z,tx,tz=frame(G,s[k]); x=X[:,None]-tz[:,None]*l[None]; z=Z[:,None]+tx[:,None]*l[None]; r=np.stack([x,np.full_like(x,400),z,x*0,x*0-1,x*0],-1).reshape(-1,6).astype(np.float32)
    out[k]=(400-sc.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy()-GEO-H0).reshape(x.shape); del sc; gc.collect()
np.savez(D+'nappe.npz',s=s,l=l,y=out); print(np.isfinite(out).mean())
