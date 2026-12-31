# vo.py ax s0 s1 pas l0 l1 res f
from ortho import *; import sys,pickle
ax=sys.argv[1]; a0,a1,pas,l0,l1,res=[float(v) for v in sys.argv[2:8]]
if ax=='G': AX['G']=pickle.load(open('/home/claude/lyon7/axeG.pkl','rb'))[0]
im=[]
for a in np.arange(a0,a1,pas):
    B=bande(ax,a,a+pas,l0,l1,res).copy()
    for k in np.arange(np.ceil(a/50)*50,a+pas,50): x=int((k-a)/res); cv2.line(B,(x,0),(x,8),(0,255,255),1); cv2.putText(B,str(int(k)),(x+2,12),0,.45,(0,255,255),1)
    for l in np.arange(np.ceil(l0/10)*10,l1,10): y=int((l-l0)/res); cv2.line(B,(0,y),(B.shape[1],y),(0,0,255) if l==0 else (0,220,255),1); cv2.putText(B,str(int(l)),(1,y-2),0,.4,(80,160,255),1)
    im+=[B,np.full((3,B.shape[1],3),255,np.uint8)]
cv2.imwrite('/tmp/o.jpg',np.vstack(im),[1,88]); print(np.vstack(im).shape)
