# retire des anciens fonds lointains (m*, f*, h) ce qui recouvre le nouveau tronçon
from bake import *; import glob,shutil
O='/home/claude/lyon/out/'; os.makedirs('/home/claude/lyon/loin_orig',exist_ok=True)
for f in sorted(glob.glob(O+'[mfh]*.bin')):
    b_=os.path.basename(f); o='/home/claude/lyon/loin_orig/'+b_
    if not os.path.exists(o): shutil.copy2(f,o)
    b=open(o,'rb').read(); nv,ni=np.frombuffer(b,np.uint32,2); q=np.frombuffer(b,'<f4',6,8); p=np.frombuffer(b,np.uint16,nv*4,32).reshape(-1,4)[:,:3]/65535*q[3:]+q[:3]; t0=32+nv*16; dt=np.uint16 if nv<65536 else np.uint32; ix=np.frombuffer(b,dt,ni,t0).reshape(-1,3)
    c=np.zeros(len(ix),bool)
    for u in(p[ix].mean(1),p[ix[:,0]],p[ix[:,1]],p[ix[:,2]]): s,l=sl(u[:,0],u[:,2]); c|=(s>3302)&(s<6700)&(np.abs(l)<(60 if u is None else 74))
    j=ix[~c]; open(f,'wb').write(np.array([nv,j.size],np.uint32).tobytes()+b[8:t0]+j.astype(dt).tobytes()); print(b_,len(ix),int(c.sum()),end=' | ')
