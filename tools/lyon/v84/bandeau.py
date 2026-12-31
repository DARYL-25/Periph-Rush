# bandeau.py s0 s1 [s0 s1 …] : chaussée vue de dessus avec la position des lignes du jeu
import sys; from marques import *
import marques; marques.V84=1
O=[]; A=list(map(int,sys.argv[1:]))
for s0,s1 in zip(A[::2],A[1::2]):
    q=np.arange(s0,s1,.1); l=np.arange(-3,17,.1); o=np.zeros((len(l),len(q),3),np.uint8)
    for c in range(s0//100,(s1-1)//100+1):
        b=bande(c)
        if b is None: continue
        im,a,p=b; k=(q//100).astype(int)==c; X=np.repeat(((q[k]-c*100)*im.shape[1]/100)[None].astype(np.float32),len(l),0); Y=np.repeat(((l-a)/p)[:,None].astype(np.float32),k.sum(),1); o[:,k]=cv2.remap(im,X,Y,cv2.INTER_AREA,borderValue=(60,0,60))
    for k in range(5):
        for x in range(0,len(q),40): y=int((lig(k,q[x])+3)*10); cv2.circle(o,(x,y),1,(0,0,255),-1)
    for x in range(0,len(q),200): cv2.putText(o,str(int(q[x])),(x,10),0,.4,(0,255,255),1)
    O.append(o)
w=max(o.shape[1] for o in O); cv2.imwrite('/tmp/m.jpg',np.vstack([cv2.copyMakeBorder(o,0,6,0,w-o.shape[1],0) for o in O]))
