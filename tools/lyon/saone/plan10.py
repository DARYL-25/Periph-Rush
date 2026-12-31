import sys,cv2,numpy as np
from tab10 import *
from ortho import sample
import pickle
def strip(s0,s1,r=.25,l0=-65,l1=65):
    s=np.arange(s0,s1,r); l=np.arange(l0,l1,r); S,Lm=np.meshgrid(s,l); X,Z,tx,tz=frame(G,np.minimum(S,L-1.001).ravel()); e=np.maximum(S.ravel()-(L-1.001),0); x=(X-tz*Lm.ravel()+tx*e).reshape(S.shape); z=(Z+tx*Lm.ravel()+tz*e).reshape(S.shape); return x,z
if __name__=='__main__':
    a,b=map(float,sys.argv[1:3]); x,z=strip(a,b); im=sample(x,z,1); 
    f=val(SOLR,x.ravel(),z.ravel()).reshape(x.shape); h=np.where(np.isfinite(f),np.clip((f+4)/24,0,1)*255,0).astype(np.uint8); c=cv2.applyColorMap(h,cv2.COLORMAP_TURBO); c[~np.isfinite(f)]=0
    h2=val(HAR,x.ravel(),z.ravel()).reshape(x.shape); d=cv2.applyColorMap(np.clip((h2+4)/40*255,0,255).astype(np.uint8),cv2.COLORMAP_TURBO); d[~(h2>-50)]=0
    for A in(im,c,d):
        for s in range(int(a)//20*20+20,int(b),20): X=int((s-a)/.25); cv2.line(A,(X,0),(X,A.shape[0]),(255,255,255),1); cv2.putText(A,str(s),(X+2,12),0,.4,(0,255,255),1)
        for l in(-40,-20,0,20,40): cv2.line(A,(0,int((l+65)/.25)),(12,int((l+65)/.25)),(0,255,255),2)
    cv2.imwrite('/tmp/m.jpg',np.vstack([im,c,d]))
