# fonds lointains du sud : éclats au-dessus de l'eau, lamelles, et usine remplacée par de la géométrie nette
from bake import *; from sols import val; import glob,shutil
O=D+'out/'; E=np.load(D+'eau.npy'); os.makedirs(D+'loin_orig',exist_ok=True)
for f in sorted(glob.glob(O+'z[mf]*.bin')):
    b_=os.path.basename(f); o=D+'loin_orig/'+b_
    if not os.path.exists(o): shutil.copy2(f,o)
    b=open(o,'rb').read(); nv,ni=np.frombuffer(b,np.uint32,2); q=np.frombuffer(b,'<f4',6,8); p=np.frombuffer(b,np.uint16,nv*4,32).reshape(-1,4)[:,:3]/65535*q[3:]+q[:3]; t0=32+nv*16; dt=np.uint16 if nv<65536 else np.uint32; ix=np.frombuffer(b,dt,ni,t0).reshape(-1,3)
    c=p[ix].mean(1); s,l=sl(c[:,0],c[:,2]); g=((c[:,0]-rx)*2>1)&((c[:,0]-rx)*2<SOL.shape[1]-2)&((c[:,2]-rz)*2>1)&((c[:,2]-rz)*2<SOL.shape[0]-2); cut=g&val(E,c[:,0],c[:,2])&(c[:,1]<14)
    e=np.stack([np.linalg.norm(p[ix[:,k]]-p[ix[:,(k+1)%3]],axis=1) for k in range(3)],1).max(1); a=np.linalg.norm(np.cross(p[ix[:,1]]-p[ix[:,0]],p[ix[:,2]]-p[ix[:,0]]),axis=1); cut|=(e>40)&(a/e<3)
    cut|=(s>2300)&(s<3304)&(np.abs(l)<76); cut|=(s>4940)&(s<5430)&(l>100)&(l<235)&(c[:,1]>1.5)
    j=ix[~cut]; open(f,'wb').write(np.array([nv,j.size],np.uint32).tobytes()+b[8:t0]+j.astype(dt).tobytes()); print(b_,len(ix),int(cut.sum()),end=' | ')
