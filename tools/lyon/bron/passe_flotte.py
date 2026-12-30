from flotte import *; import subprocess,shutil
A='/home/claude/periph-rush/assets/lyon/'
for d,g,am in(('/home/claude/lyon4/out/','w',900),('/home/claude/lyon5/out/','u',900),('/home/claude/lyon5/out/','b',250)):
    F=[f for f in sorted(glob.glob(d+g+'*.bin')) if g!='b' or os.path.basename(f)[1:-4].isdigit()]
    sc=o3d.t.geometry.RaycastingScene(); S=F+glob.glob('/home/claude/lyon5/out/[sq][0-9]*.bin')+(glob.glob('/home/claude/lyon4/out/[sbq][0-9]*.bin') if g!='b' else [])
    for f in S:
        _,_,_,p,ix=lire(f)
        if len(ix): sc.add_triangles(o3d.core.Tensor(p.astype(np.float32)),o3d.core.Tensor(ix.astype(np.uint32)))
    for f in F:
        b,nv,dt,p,ix=lire(f)
        if not len(ix): continue
        c,n=flottants(p,ix,sc,amax=am)
        if n and c.sum()<len(ix): j=ix[~c]; open(f,'wb').write(np.array([nv,j.size],np.uint32).tobytes()+b[8:32+nv*16]+j.astype(dt).tobytes()); print(os.path.basename(f)[:-4],n,int(c.sum()),end=' | '); subprocess.run(['node','pack.mjs',f,A+os.path.basename(f)[:-4]+'.mo'],cwd='/tmp/k',check=True,stdout=subprocess.DEVNULL)
