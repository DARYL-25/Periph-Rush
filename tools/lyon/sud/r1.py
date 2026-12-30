import sys,cv2,numpy as np
from ortho import bande
from passe1 import frame,G,sl
a=float(sys.argv[1]); n=int(sys.argv[2]) if len(sys.argv)>2 else 5; w=float(sys.argv[3]) if len(sys.argv)>3 else 120
l0,l1=10,37; L=[]
for k in range(n):
    im=bande('G',a+k*w,a+(k+1)*w,l0,l1,.06)
    if k==0: print(im.shape)
    if im.shape[0]>im.shape[1]: im=cv2.rotate(im,cv2.ROTATE_90_COUNTERCLOCKWISE)
    for s in range(0,int(w),10): cv2.line(im,(int(s/.06),0),(int(s/.06),12 if s%50 else 30),(0,255,255),2); 
    for l in range(l0,l1,5): cv2.line(im,(0,int((l-l0)/.06)),(20,int((l-l0)/.06)),(0,0,255),2)
    cv2.putText(im,str(int(a+k*w)),(30,30),0,1,(0,255,255),2); L.append(im)
cv2.imwrite('/tmp/m.jpg',np.vstack(L),[1,85])
