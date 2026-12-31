# départ : l'ancien sol des 47 premiers mètres laisse la place au relief continu (s358)
import numpy as np
from terre10 import altitude,ppv,D
from tabliers10 import FIN
def tri(src,dst,garde):
    b=open(src,'rb').read(); nv,ni=map(int,np.frombuffer(b,np.uint32,2)); q=np.frombuffer(b,'<f4',6,8); P=np.frombuffer(b,np.uint16,nv*4,32).reshape(-1,4)[:,:3]/65535*q[3:]+q[:3]; t=np.uint16 if nv<65536 else np.uint32; o=32+nv*16; I=np.frombuffer(b,t,ni,o).reshape(-1,3); c=P[I].mean(1); s,l,d=ppv(c[:,0],c[:,2]); h=c[:,1]-altitude(c[:,0].reshape(1,-1),c[:,2].reshape(1,-1))[0]; k=garde(s-FIN,l,h,d); print(dst[-7:],len(I),k.sum()); I=I[k]; open(dst,'wb').write(np.array([nv,I.size],np.uint32).tobytes()+b[8:o]+I.astype(t).tobytes())
O='/home/claude/lyon/out/'
tri('/home/claude/lyon10/s0_orig.bin',O+'s0.bin',lambda s,l,h,d:s>=46); tri('/home/claude/lyon10/b0_orig.bin',O+'b0.bin',lambda s,l,h,d:(s>=47)|(d>=61)|((h>1.4)&(np.abs(l)>30)))
