from bake import *; from flotte import *; import subprocess
for f in('/home/claude/lyon2/out/zf11.bin','/home/claude/lyon3/out/ym10.bin'):
    b,nv,dt,p,ix=lire(f); c=p[ix].mean(1); s,l=sl(c[:,0],c[:,2]); k=(s>7350)&(s<7369)&(l>-184)&(l<-130)&(c[:,1]>4.8); print(k.sum()); j=ix[~k]
    open(f,'wb').write(np.array([nv,j.size],np.uint32).tobytes()+b[8:32+nv*16]+j.astype(dt).tobytes()); subprocess.run(['node','pack.mjs',f,'/home/claude/periph-rush/assets/lyon/'+os.path.basename(f)[:-4]+'.mo'],cwd='/tmp/k',check=True,stdout=subprocess.DEVNULL)
