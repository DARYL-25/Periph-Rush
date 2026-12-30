import sys; from bake import *
T=np.load(D+'tables.npz')
def lire(f):
    b=open(f,'rb').read(); nv,ni=np.frombuffer(b,np.uint32,2); q=np.frombuffer(b,'<f4',6,8); p=np.frombuffer(b,np.uint16,nv*4,32).reshape(-1,4)[:,:3]/65535*q[3:]+q[:3]; t0=32+nv*16; return p,np.frombuffer(b,np.uint16 if nv<65536 else np.uint32,ni,t0).reshape(-1,3)
import glob
for a in sys.argv[1].split(','):
    s,l=map(float,a.split(':')); X,Z,tx,tz=[float(v[0]) for v in frame(G,np.array([s]))]; x,z=X-tz*l,Z+tx*l; h=T['hS'][int(s)]; o=[]
    for f in glob.glob(D+'out/[sqib][0-9]*.bin'):
        p,ix=lire(f)
        if not(p[:,0].min()<=x<=p[:,0].max() and p[:,2].min()<=z<=p[:,2].max()): continue
        sc=o3d.t.geometry.RaycastingScene(); sc.add_triangles(o3d.core.Tensor(p.astype(np.float32)),o3d.core.Tensor(ix.astype(np.uint32))); y=60.
        for _ in range(8):
            t=float(sc.cast_rays(o3d.core.Tensor(np.array([[x,y,z,0,-1,0]],np.float32)))['t_hit'][0].item())
            if not np.isfinite(t): break
            y-=t; o.append((round(y-h,2),os.path.basename(f))); y-=.01
    print(a,'h',round(float(h),2),sorted(o))
