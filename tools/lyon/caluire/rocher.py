# grand mur de béton projeté de Rochecardon : parement redressé depuis les vues Panoramax (Licence Ouverte, 2020)
import json,cv2,numpy as np
from fosse import T,sol,pt,G,D,HP,HT
src=open('pl.py').read(); src=src[src.index("PH="):src.index("def vue")]
import os,subprocess; exec(src)
O=[o for o in json.load(open(D+'pano_s.json')) if o['fov']==360 and o['col'][:8] in('a7653b84','bb2193df','d8faa194') and 28236<o['s']<28440 and 2<o['l']<30]
sel=[]
for q in np.arange(28238,28440,9.):
    c=[o for o in O if abs(o['s']-q)<6]; 
    if c: sel.append(min(c,key=lambda o:abs(o['s']-q)-(4 if o['col'][:2]=='a7' and q<28310 or o['col'][:2]!='a7' and q>28330 else 0)))
sel=list({o['id']:o for o in sel}.values()); print([(round(o['s']),round(o['l']),o['col'][:4]) for o in sel])
PY=HP/26.
def capt(x,z,o): return np.degrees(np.arctan2(x-o['x'],-(z-o['z'])))
for c in(282,283,284):
    s=c*100+np.arange(0,100,.25); h=np.arange(HP)[::-1]/PY; ht=T['hS'][s.astype(int)]
    L=np.arange(10,60,.25); Y=np.stack([sol(s,np.full(len(s),l)) for l in L])-ht[None]   # hauteur relative selon l
    Y=np.maximum.accumulate(np.where((L[:,None]<T['BR'][s.astype(int)][None]),-9,Y),0); W=np.empty((HP,len(s)))
    for j in range(len(s)): W[:,j]=np.interp(h,Y[:,j]+np.arange(len(L))*1e-4,L)
    x,z=pt(np.repeat(s[None],HP,0).ravel(),W.ravel()); x=x.reshape(HP,-1);z=z.reshape(HP,-1); y=h[:,None]+ht[None]
    acc=np.zeros((HP,len(s),3),np.float32); wt=np.full((HP,len(s)),1e-6,np.float32)
    x2=cv2.resize(x.astype(np.float32),(2048,HP)); z2=cv2.resize(z.astype(np.float32),(2048,HP)); y2=cv2.resize(y.astype(np.float32),(2048,HP)); acc=np.zeros((HP,2048,3),np.float32); wt=np.full((HP,2048),1e-6,np.float32); s2=c*100+np.arange(2048)/20.48
    for o in sel:
        w=np.clip(1-np.abs(s2-o['s']-3)/14,0,1)**3
        if w.max()<=0: continue
        I=img(o,'hd'); 
        if I is None: continue
        H_,W_=I.shape[:2]; i=int(o['s']); yc=T['hS'][i]+2.35 if o['l']<11 or o['s']<28312 else float(sol(np.array([o['s']]),np.array([o['l']]))[0])+2.35
        dx,dz,dy=x2-o['x'],z2-o['z'],y2-yc; a=np.radians(np.degrees(np.arctan2(dx,-dz))-o['az']); e=np.arctan2(dy,np.hypot(dx,dz)); u=((a/(2*np.pi)+.5)%1)*W_; v=(.5-e/np.pi)*H_; px=cv2.remap(I,u.astype(np.float32),v.astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype(np.float32)
        g=np.exp(np.log(np.clip(px.reshape(-1,3),6,250)).mean(0)); px=np.clip(px*(np.array((70,84,98))/g),0,255)   # exposition ramenée à une valeur commune
        k=w[None]*np.ones((HP,1)); acc+=px*k[...,None]; wt+=k
    im=acc/wt[...,None]; vide=wt<1e-4
    if vide.any() and not vide.all():
        q=np.flatnonzero(~vide[0]); im[:,np.flatnonzero(vide[0])]=im[:,q[(np.arange(vide[0].sum()))%len(q)]]
    cv2.imwrite(D+f'rocher_{c}.png',np.clip(im*1.12,0,255).astype(np.uint8)); print(c,float((~vide).mean()))
cv2.imwrite('/tmp/m.jpg',np.vstack([cv2.imread(D+f'rocher_{c}.png') for c in(282,283,284)]))
