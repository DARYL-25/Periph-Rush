# quel fichier contient ce que l'on voit à tel pixel : vise.py "s,l,h>s2,l2,h2" x,y (0..1)
import sys; from bake import *; from flotte import *
ASP=1.875
T=np.load(D+'tables.npz'); v=list(map(float,sys.argv[1].replace('>',',').split(',')))
def P(s,l,h): X,Z,tx,tz=[float(a[0]) for a in frame(G,np.array([s]))]; return np.array([X-tz*l,T['hS'][int(s)]+h,Z+tx*l])
c=P(*v[:3]); d=P(*v[3:6])-c; d/=np.linalg.norm(d); r=np.cross(d,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,d); k=np.tan(np.pi/6)
M=[]; sc=o3d.t.geometry.RaycastingScene()
for f in glob.glob('/home/claude/lyon8/out/[sqiby]*.bin')+glob.glob('/home/claude/lyon3/out/[z]*.bin'):
    if 'v' in os.path.basename(f): continue
    _,_,_,p,ix=lire(f)
    if len(ix): sc.add_triangles(o3d.core.Tensor(p.astype(np.float32)),o3d.core.Tensor(ix.astype(np.uint32))); M.append((f,p,ix))
for a in sys.argv[2:]:
    x,y=map(float,a.split(',')); 
    for ox in(-.004,0,.004):
        for oy in(-.006,0,.006):
            q=d+r*((x+ox)*2-1)*k*ASP+u*(1-(y+oy)*2)*k; q/=np.linalg.norm(q); h=sc.cast_rays(o3d.core.Tensor(np.r_[c,q][None].astype(np.float32))); t=float(h['t_hit'][0].item())
            if np.isfinite(t):
                f,p,ix=M[int(h['geometry_ids'][0].item())]; w=c+q*t; s,l=sl(w[[0]],w[[2]]); L,A,_=comps(p,ix); j=L[int(h['primitive_ids'][0].item())]; print(a,os.path.basename(f),round(t),'s',round(float(s[0])),'l',round(float(l[0])),'y',round(float(w[1]),1),'aire',round(float(A[j])))
