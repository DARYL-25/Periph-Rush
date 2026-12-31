# r0 : les 60 premiers mètres du parcours, autrefois sous une dalle, refaits comme le reste
import sys; sys.path.insert(0,'/home/claude/lysao'); import json,cv2,numpy as np,os
from route8 import enrobe,peindre; from ortho import sample,frame
D0='/home/claude/lyon/rt/0.png'; b='/home/claude/lyon10/rt/r0_orig.png'
if not os.path.exists(b): cv2.imwrite(b,cv2.imread(D0))
im=cv2.imread(b).astype(np.float32); n=im.shape[0]; a=-11; print(im.shape,im[:, 1400:].mean((0,1)))
im=cv2.resize(im,(2048,n),interpolation=cv2.INTER_CUBIC)
s=(np.arange(2048)+.5)*100/2048; l=a+(np.arange(n)+.5)*.06; e=enrobe(n,357).astype(np.float32)
P=lambda f,w,*q,**k: peindre(e,a,0,f,w,*q,**k)
c=lambda v:(lambda q:np.full(np.shape(q),float(v)))
P(c(1.37),.22);P(c(8.08),.22);P(c(4.7),.17,12.5,3.1,3.); P(c(-.77),.22); P(lambda q:np.interp(q,(0,15,40,100),(-6.8,-7.,-8.2,-8.4)),.22); P(lambda q:np.interp(q,(0,15,40,100),(-3.8,-3.9,-4.5,-4.6)),.17,12.5,3.1,7.)
r=(l>2)&(l<4.2); m1=np.median(im[r][:,1300:1900],(0,1)); m0=np.median(e[r],(0,1)); e+=m1-m0
w=np.clip((66-s)/10,0,1)[None,:,None]; o=im*(1-w)+e*w; cv2.imwrite(D0,np.clip(o,0,255).astype(np.uint8)); cv2.imwrite('/tmp/n.jpg',np.vstack([im,o])[:, :1700])
