# restes de véhicules (pare-brise, toits) oubliés par le nettoyage automatique : petites taches compactes au milieu de l'enrobé
import cv2,numpy as np,sys,os
from passe1 import D
V=[]
for c in(311,312,313,314,315,316,317,318,319,320,321,327,328,329,330,331,332):
    f=D+f'out/s{c}.png'; im=cv2.imread(f); m=cv2.medianBlur(im,101); g=cv2.GaussianBlur(im,(0,0),1.5).astype(np.int16); L=m.mean(2); asp=(np.ptp(m.astype(np.int16),axis=2)<16)&(L>62)&(L<135); d=np.abs(g-m).max(2); k=((d>20)&asp).astype(np.uint8); k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((5,5)))
    n,lb,st,ce=cv2.connectedComponentsWithStats(k); M=np.zeros(k.shape,np.uint8); q=0
    for i in range(1,n):
        a=st[i,4]
        if not 110<a<3800: continue
        x,y,w,h=st[i,:4]; r=lb[y:y+h,x:x+w]==i; pts=cv2.findNonZero(r.astype(np.uint8)); (_,(rw,rh),_)=cv2.minAreaRect(pts); e=max(rw,rh)/max(1,min(rw,rh)); reg=im[y:y+h,x:x+w][r]; blanc=(reg.min(1)>165).mean()
        if e>3.4 or max(rw,rh)>100 or blanc>.45: continue
        ring=asp[max(0,y-14):y+h+14,max(0,x-14):x+w+14].mean()
        if ring<.93: continue
        M[y:y+h,x:x+w][r]=1; q+=1; 
        if len(V)<60: V.append(cv2.resize(im[max(0,y-30):y+h+30,max(0,x-30):x+w+30],(150,150)))
    if not q: continue
    M=cv2.dilate(M,np.ones((13,13))); w=cv2.GaussianBlur(M.astype(np.float32),(0,0),3)[...,None]; rg=np.random.default_rng(c); br=cv2.GaussianBlur(rg.normal(0,1,im.shape[:2]).astype(np.float32),(0,0),1.1)[...,None]; br*=5/br.std(); o=np.clip(im*(1-w)+(m+br)*w,0,255).astype(np.uint8); print(c,q)
    if os.environ.get('E'): cv2.imwrite(f,o)
V+= [V[0]*0]*(-len(V)%15); cv2.imwrite('/tmp/n.jpg',np.vstack([np.hstack(V[i:i+15]) for i in range(0,len(V),15)]))
