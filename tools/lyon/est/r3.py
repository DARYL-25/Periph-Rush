import sys,cv2,numpy as np,pickle
from ortho import bande
from passe1 import G
LN=pickle.load(open('/home/claude/lyon/pcrs_sl.pkl','rb')); C=[(0,0,255),(255,0,255),(0,255,255)]
a=float(sys.argv[1]); n=int(sys.argv[2]); w=float(sys.argv[3]); r=.06; l0,l1=10,37; L=[]
for k in range(n):
    s0=a+k*w; im=bande('G',s0,s0+w,l0,l1,r).copy()
    for q,c in zip(LN.values(),C):
        for p in q: cv2.polylines(im,[np.round(np.c_[(p[:,0]-s0)/r,(p[:,1]-l0)/r]*8).astype(int)],False,c,2,16,3)
    cv2.putText(im,str(int(s0)),(10,30),0,1,(0,255,255),2); L.append(im)
cv2.imwrite('/tmp/m.jpg',np.vstack(L),[1,85])
