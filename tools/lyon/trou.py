from passe1 import *; import json
R=json.loads(open('/tmp/rays.txt').read().strip().splitlines()[-1]); 
for o,d in R:
    o=np.array(o);d=np.array(d); t=np.arange(20,900,1.); p=o+d*t[:,None]; h=sol(p[:,0],p[:,2]); k=np.flatnonzero(p[:,1]<h); 
    if len(k): q=p[k[0]]; s,l=sl(q[:1],q[2:3]); print('sol a',t[k[0]],q.round(),s.round(),l.round(), 'veg',veg(q[:1],q[2:3]))
import glob
def sc_(fs):
    sc=o3d.t.geometry.RaycastingScene()
    for g in fs:
        z=np.load(g); 
        if len(z['i']): sc.add_triangles(o3d.core.Tensor(z['v'].astype(np.float32)),o3d.core.Tensor(z['i'].astype(np.uint32)))
    return sc
ray=o3d.core.Tensor(np.array([o+d for o,d in R],np.float32)); print('b1 proche',sc_(D+f'b1/{c}.npz' for c in range(33)).cast_rays(ray)['t_hit'].numpy()); print('b1 loin',sc_(glob.glob(D+'b1/[mfh]*.npz')).cast_rays(ray)['t_hit'].numpy())
def lis(f):
    b=open(f,'rb').read(); nv,ni=np.frombuffer(b,np.uint32,2); lo,ex=np.frombuffer(b,'<f4',6,8).reshape(2,3); p=np.frombuffer(b,np.uint16,nv*4,32).reshape(-1,4)[:,:3]/65535*ex+lo; o=32+nv*16; ix=np.frombuffer(b,np.uint16 if nv<65536 else np.uint32,ni,o).reshape(-1,3); return p,ix.astype(int)
for g in sorted(glob.glob(D+'out/[mfh]*.bin')):
    p,i=lis(g); s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(p.astype(np.float32)),o3d.core.Tensor(i.astype(np.uint32))); t=s.cast_rays(ray)['t_hit'].numpy()
    if np.isfinite(t).any(): print(os.path.basename(g),len(i),t.round())
for g in('m50','m60','m70'): z=np.load(D+f'b1/{g}.npz'); print(g,sc_([D+f'b1/{g}.npz']).cast_rays(ray)['t_hit'].numpy().round())
