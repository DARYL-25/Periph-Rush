# vue redressée le long de l'axe BD TOPO (S) pour lire le marquage gauche
from ortho import *; import sys
a0,a1,pas,l0,l1,res=[float(v) for v in sys.argv[1:7]]; im=[]
for a in np.arange(a0,a1,pas):
    B=bande('S',a,a+pas,l0,l1,res)
    for k in range(0,int(pas),50): cv2.putText(B,str(int(a+k)),(int(k/res),16),0,.55,(0,255,255),2)
    for l in range(int(l0)+2,int(l1),4): y=int((l-l0)/res); cv2.line(B,(0,y),(12,y),(0,0,255),2); cv2.putText(B,str(l),(14,y+4),0,.4,(0,0,255),1)
    im+=[B,np.full((3,B.shape[1],3),255,np.uint8)]
cv2.imwrite('/tmp/b1.jpg',np.vstack(im))
