# fond « loin » : l'ancien volume grossier de Perrache laisse la place au bâtiment construit
import numpy as np,glob,os,shutil
from terre10 import ppv
R='/home/claude/lyon10/loin_orig/'; os.makedirs(R,exist_ok=True); O='/home/claude/lyon/out/'; X=[]
for f in sorted(glob.glob(O+'[fmh][0-9]*.bin')+[O+'h.bin']):
    n=os.path.basename(f)
    if not os.path.exists(f): continue
    if not os.path.exists(R+n): shutil.copy(f,R+n)
    b=open(R+n,'rb').read(); nv,ni=map(int,np.frombuffer(b,np.uint32,2)); q=np.frombuffer(b,'<f4',6,8); P=np.frombuffer(b,np.uint16,nv*4,32).reshape(-1,4)[:,:3]/65535*q[3:]+q[:3]; t=np.uint16 if nv<65536 else np.uint32; I=np.frombuffer(b,t,ni,32+nv*16).reshape(-1,3); k=np.zeros(len(I),bool)
    for w in(None,0,1,2): c=P[I].mean(1) if w is None else P[I[:,w]]; s,l,d=ppv(c[:,0],c[:,2]); k|=(s>35100)&(s<35793+66)&(d<62)
    c=P[I].mean(1); s,l,d=ppv(c[:,0],c[:,2]); k|=(s>35400)&(s<35793+66)&(d<128)
    if k.any(): I=I[~k]; open(O+n,'wb').write(np.array([nv,I.size],np.uint32).tobytes()+b[8:32+nv*16]+I.astype(t).tobytes()); X.append(n[:-4]); print(n,k.sum(),'/',len(k))
A='/home/claude/periph-rush/assets/lyon/'; import subprocess; subprocess.run(['node','pack.mjs']+[v for n in X for v in(O+n+'.bin',A+n+'.mo')],cwd='/tmp/k',check=True)
