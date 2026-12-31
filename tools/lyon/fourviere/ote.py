# retire d'un maillage cuit les triangles d'une zone (s0,s1,l0,l1) : la tour et la tête de Fourvière sont modélisées
import sys,numpy as np
from passe1 import sl,D
def tri(f,z):
    b=open(f,'rb').read(); nv,ni=map(int,np.frombuffer(b,np.uint32,2)); q=np.frombuffer(b,'<f4',6,8); P=np.frombuffer(b,np.uint16,nv*4,32).reshape(-1,4)[:,:3]/65535*q[3:]+q[:3]; t=np.uint16 if nv<65536 else np.uint32; o=32+nv*16; I=np.frombuffer(b,t,ni,o).reshape(-1,3)
    k=np.zeros(len(I),bool)
    for a in(0,1,2,None):
        c=P[I].mean(1) if a is None else P[I[:,a]]; s,l=sl(c[:,0],c[:,2]); k|=(s>z[0])&(s<z[1])&(l>z[2])&(l<z[3])
    print(f[-9:],k.sum()); I=I[~k]; open(f,'wb').write(np.array([nv,I.size],np.uint32).tobytes()+b[8:o]+I.astype(t).tobytes())
for f in('b331','b332','b333','pba','pbb','pbc','pbd'): tri(D+f'out/{f}.bin',(33206,33292,-21,19.5))
