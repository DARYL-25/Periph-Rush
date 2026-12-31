# retire du photomaillage proche ce que la géométrie redessinée remplace (gare de péage de Vaise, passerelle, anneau)
from passe1 import *; import shutil
O=D+'out/'; os.makedirs(D+'b_orig',exist_ok=True)
for c in (297,298,299,300):
    f=O+f'b{c}.bin'; o=D+f'b_orig/b{c}.bin'
    if not os.path.exists(o): shutil.copy2(f,o)
    b=open(o,'rb').read(); nv,ni=np.frombuffer(b,np.uint32,2); q=np.frombuffer(b,'<f4',6,8); k=32; p=np.frombuffer(b,np.uint16,nv*4,k).reshape(-1,4)[:,:3]/65535*q[3:]+q[:3]; t0=k+nv*16; dt=np.uint16 if nv<65536 else np.uint32; ix=np.frombuffer(b,dt,ni,t0).reshape(-1,3)
    ce=p[ix].mean(1); s,l=sl(ce[:,0],ce[:,2]); cut=(s>29895)&(s<29952)&(l>-40)&(l<40)|(np.abs(l)<14)
    j=ix[~cut]; open(f,'wb').write(np.array([nv,j.size],np.uint32).tobytes()+b[8:t0]+j.astype(dt).tobytes()); print(c,len(ix),int(cut.sum()))
