# tr.py s0 s1 pas l0 l1 res : orthophoto redressée sur l'axe G avec grille (s tous les 10 m, latéral tous les 5 m)
from ortho import *; import sys,pickle
AX['G']=pickle.load(open('/home/claude/lyon8/axeG.pkl','rb'))[0]
a0,a1,pas,l0,l1,res=[float(v) for v in sys.argv[1:7]]; im=[]
for a in np.arange(a0,a1,pas):
    B=bande('G',a,a+pas,l0,l1,res).copy(); O=B.copy()
    for k in np.arange(np.ceil(a/10)*10,a+pas,10): x=int((k-a)/res); cv2.line(O,(x,0),(x,B.shape[0]),(255,255,0) if k%50==0 else (200,200,120),1)
    for l in np.arange(np.ceil(l0/5)*5,l1,5): y=int((l-l0)/res); cv2.line(O,(0,y),(B.shape[1],y),(0,255,255) if l else (0,0,255),1)
    B=cv2.addWeighted(B,.68,O,.32,0)
    for k in np.arange(np.ceil(a/50)*50,a+pas,50): cv2.putText(B,str(int(k)),(int((k-a)/res)+2,14),0,.5,(0,255,255),2)
    for l in np.arange(np.ceil(l0/5)*5,l1,5): cv2.putText(B,str(int(l)),(1,int((l-l0)/res)-2),0,.4,(80,160,255),1)
    im+=[B,np.full((3,B.shape[1],3),255,np.uint8)]
cv2.imwrite('/tmp/t.jpg',np.vstack(im),[1,90])
