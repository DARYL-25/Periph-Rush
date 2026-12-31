# couverture en plan des reliefs s350-s358 : cases sans aucun triangle, en repère (s,l)
import numpy as np,cv2
from terre10 import D
from tabliers10 import monde
import plan10; from tabliers10 import G; plan10.G=G; plan10.L=len(G[0])
T=[]
for c in range(350,359):
    b=open(D+f'out/s{c}.bin','rb').read(); nv,ni=map(int,np.frombuffer(b,np.uint32,2)); q=np.frombuffer(b,'<f4',6,8); P=np.frombuffer(b,np.uint16,nv*4,32).reshape(-1,4)[:,:3]/65535*q[3:]+q[:3]; T.append(P[np.frombuffer(b,np.uint16 if nv<65536 else np.uint32,ni,32+nv*16).reshape(-1,3)][:,:,[0,2]])
T=np.concatenate(T); lo=T.min((0,1))-2; r=.25; H=((T.max((0,1))-lo)/r).astype(int)+4; m=np.zeros((H[1],H[0]),np.uint8)
for t in np.round((T-lo)/r*16).astype(np.int32): cv2.fillConvexPoly(m,t,1,shift=4)
O=[]
for a in((35030,35445),(35440,35855)):
    x,z=plan10.strip(*a,l0=-70,l1=70); v=m[np.clip(((z-lo[1])/r).astype(int),0,H[1]-1),np.clip(((x-lo[0])/r).astype(int),0,H[0]-1)]*255; v=cv2.cvtColor(v,cv2.COLOR_GRAY2BGR)
    for s in range(a[0]//20*20+20,a[1],20): cv2.putText(v,str(s),(int((s-a[0])/.25),12),0,.4,(0,0,255),1)
    for l in(-40,-20,0,20,40): cv2.line(v,(0,int((l+70)*4)),(15,int((l+70)*4)),(0,0,255),2)
    O.append(v)
cv2.imwrite('/tmp/m.jpg',np.vstack(O))
