# retire du fond lointain précédent (y*) ce qui recouvre le nouveau tronçon
from bake import *; import glob,shutil,subprocess
O='/home/claude/lyon6/out/'; os.makedirs('/home/claude/lyon6/loin_orig6',exist_ok=True)
for f in sorted(glob.glob(O+'t*.bin')):
    b_=os.path.basename(f); o='/home/claude/lyon6/loin_orig6/'+b_
    if not os.path.exists(o): shutil.copy2(f,o)
    b=open(o,'rb').read(); nv,ni=np.frombuffer(b,np.uint32,2); q=np.frombuffer(b,'<f4',6,8); p=np.frombuffer(b,np.uint16,nv*4,32).reshape(-1,4)[:,:3]/65535*q[3:]+q[:3]; t0=32+nv*16; dt=np.uint16 if nv<65536 else np.uint32; ix=np.frombuffer(b,dt,ni,t0).reshape(-1,3); c=np.zeros(len(ix),bool)
    for w in((1/3,1/3),(1,0),(0,1),(0,0),(.5,.5),(.5,0),(0,.5),(.2,.6),(.6,.2),(.2,.2)): u=p[ix[:,0]]*w[0]+p[ix[:,1]]*w[1]+p[ix[:,2]]*(1-w[0]-w[1]); s,l=sl(u[:,0],u[:,2]); c|=(s>20990)&(s<24900)&(np.abs(l)<76)
    from eclats import eclats; c=eclats(p,ix,c,500 if "h" not in b_ else 1500)
    j=ix[~c]; open(f,'wb').write(np.array([nv,j.size],np.uint32).tobytes()+b[8:t0]+j.astype(dt).tobytes()); print(b_,len(ix),int(c.sum()),end=' | ')
    subprocess.run(['node','pack.mjs',f,'/home/claude/periph-rush/assets/lyon/'+b_[:-4]+'.mo'],cwd='/tmp/k',check=True,stdout=subprocess.DEVNULL)
