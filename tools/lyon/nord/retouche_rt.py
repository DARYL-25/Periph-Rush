# chaussée sous les auvents de péage : béton propre recopié du parvis ensoleillé, au même latéral
import cv2,numpy as np,os,shutil
D='/home/claude/lyon7/rt/'
def org(c):
    o=D+f'{c}_o.png'
    if not os.path.exists(o): shutil.copy2(D+f'{c}.png',o)
    return cv2.imread(o)
a,b=org(239),org(240); w=a.shape[1]; assert a.shape==b.shape
im=np.hstack([a,b]).astype(np.float32); x0=w+0
A,B=w//2+520,w//2+1003; S0,S1=w//2+1012,w//2+1250; src=im[:,S0:S1]; src=np.hstack([src[:,::-1],src]); src=np.hstack([src,src[:,::-1]])[:,:B-A]
m=np.zeros(im.shape[1],np.float32); m[A:B]=1; m=cv2.GaussianBlur(m[None],(0,0),7)[0][None,:,None]; f=im.copy(); f[:,A:B]=src
n=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,im.shape[:2]).astype(np.float32),(0,0),30); n=n/n.std()*3
im=im*(1-m)+(f-6+n[...,None])*m; im=np.clip(im,0,255).astype(np.uint8); 
import json
l0,_=json.load(open(D+'239.json')); I_=[-11.2,-7.4,-3.1,.3,4.3,8.7,13.,17.4,21.8]   # passage piéton vert et blanc derrière les barrières
rng=np.random.default_rng(5); us=cv2.GaussianBlur(rng.random(im.shape[:2]).astype(np.float32),(0,0),3); us=(us-us.mean())/us.std(); X0,X1=int(92.3*20),int(94.7*20)
for a_,b_ in zip(I_[:-1],I_[1:]):
    L=np.arange(a_+.62,b_-.62,.5)
    for q,l in enumerate(L):
        y0,y1=int((l-l0)*20),int((min(l+.5,b_-.62)-l0)*20); col=np.array((226,232,232) if q%2 else (128,158,92),float); z=im[y0:y1,X0:X1].astype(float); k_=np.clip(.86-.16*np.maximum(us[y0:y1,X0:X1],0),0,1)[...,None]; im[y0:y1,X0:X1]=(z*(1-k_)+col*k_).astype(np.uint8)
cv2.imwrite(D+'239.png',im[:,:w]); cv2.imwrite(D+'240.png',im[:,w:])
c=org(243).copy(); c[:,755:1155]=c[:,257:657]; cv2.imwrite(D+'243.png',c)
