# chaussée des tunnels : enrobé du viaduc sans marquage, lignes peintes d'après voies8 ; raccord aux tranchées (fosse.py)
import cv2,json,numpy as np,os,sys
from voies8 import L; D='/home/claude/lyon8/'; O7='/home/claude/lyon7/rt/'; T=dict(np.load(D+'tables.npz')); PS=100/2048; RL=.06
def fond():
    j=json.load(open(O7+'229.json')); im=cv2.imread(O7+'229.png').astype(np.float32); im=cv2.resize(im,(2048,im.shape[0]),interpolation=cv2.INTER_AREA); a=j[0]; r=lambda l:int((l-a)/RL)
    B=im[r(5.15):r(7.75)]; med=np.median(B,1,keepdims=True); det=B-cv2.GaussianBlur(B,(0,0),30); m=np.abs(det).max(2)>38; det[m]=0; pr=med[:,0].mean(1)
    return det,float(np.median(B)),im[r(1.6):r(11)].mean()
DET,G0,_=fond(); print('gris',G0)
def enrobe(n,seed):
    rg=np.random.default_rng(seed); d=DET; h=d.shape[0]; k=int(np.ceil(n/h)); rows=[]
    for i in range(k): q=np.roll(d,rg.integers(0,2048),1); rows.append(q if i%2 else q[::-1])
    d=np.concatenate(rows)[:n]
    q=np.zeros((n,2048),np.float32); f=rg.normal(0,1,(max(2,n//40)+1,16)).astype(np.float32); f=np.c_[f,f[:,:1]]; q=cv2.resize(f,(2048,n),interpolation=cv2.INTER_CUBIC)*2.2
    return G0+d+q[...,None]
def peindre(im,a,s0,f,larg,pas=None,lon=None,ph=0,I=232.,rg=np.random.default_rng(3)):
    n=im.shape[0]; s=s0+(np.arange(2048)+.5)*PS; l=f(s); lat=a+(np.arange(n)+.5)*RL; m=np.clip((larg/2-np.abs(lat[:,None]-l[None]))/RL+.5,0,1)
    if pas: u=(s-ph)%pas; m=m*np.clip(np.minimum(u,lon-u)/PS+.5,0,1)[None]
    us=cv2.GaussianBlur(rg.normal(0,1,(n,2048)).astype(np.float32),(0,0),1.6)*3.2; m=m*np.clip(.93+us*.35,.35,1); im[:]=im*(1-m[...,None])+np.array((I-6,I,I))*m[...,None]
def zebra(im,a,s0,poly_s,inner,outer,pas=4.,ep=1.2,sens=1):
    n=im.shape[0]; s=s0+(np.arange(2048)+.5)*PS; lat=a+(np.arange(n)+.5)*RL; S,LA=np.meshgrid(s,lat); i,o=inner(s)[None],outer(s)[None]; m=(S>poly_s[0])&(S<poly_s[1])&(LA>i)&(LA<o)
    c=(i+o)/2; u=(S+sens*np.abs(LA-c)*1.3)%pas; m&=u<ep; m=cv2.GaussianBlur(m.astype(np.float32),(0,0),.7); im[:]=im*(1-m[...,None])+225*m[...,None]
def synth(c,a,n):
    s0=c*100; im=enrobe(n,c); s=s0+(np.arange(2048)+.5)*PS; lat=a+(np.arange(n)+.5)*RL
    # passages de roues un peu plus sombres au milieu des files, joints longitudinaux
    for k in range(3):
        for e in(-.85,.85): cc=(L(k,s)+L(k+1,s))/2+e; im-=(3.4*np.exp(-((lat[:,None]-cc[None])/.38)**2))[...,None]
    P=lambda *q,**k: peindre(im,a,s0,*q,**k)
    trois=lambda q:(q<25000)|(q>=30095)
    P(lambda q:L(0,q)-.03,.22)
    P(lambda q:L(1,q),.17,12.5,3.1,3.)
    if c<=249 or c>=301:
        fin=24999 if c<=249 else 1e9; P(lambda q:np.where((q<fin)&(q>30094)|(q<fin)&(c<=249),L(2,q),99.),.17,12.5,3.1,3.); P(lambda q:np.where(c>249,11.45,np.maximum(L(3,q),8.2)),.24)
    elif c==250: P(lambda q:T['SR'][np.clip(q.astype(int),0,31122)]+.05,.24)
    elif c in(281,282): P(lambda q:np.where(q<28172,L(2,q),99.),.24); P(lambda q:np.where(q>=28172,L(2,q),99.),.25,6.25,2.9,.5); P(lambda q:np.where(q>=28172,np.interp(q,(28172,28222,28232),(8.1,11.5,12.0)),99.),.24)
    elif c in(294,295): P(lambda q:np.where(q<29476,L(2,q),99.),.24); P(lambda q:np.where(q>=29476,L(2,q),99.),.25,6.25,2.9,.5); P(lambda q:np.where(q>=29476,np.interp(q,(29474,29506,29570),(8.1,11.45,12.0)),99.),.24)
    elif c==300:
        P(lambda q:L(2,q),.24) if False else P(lambda q:np.where(q<30035,L(2,q)+.1,99.),.24); P(lambda q:np.where(q>=30035,L(2,q),99.),.25,6.25,2.9,.5)
        g=lambda q:np.interp(q,(30000,30010,30040,30070),(10.6,9.9,9.3,8.2)); P(lambda q:np.where((q<30070),g(q),99.),.24); P(lambda q:np.interp(q,(30000,30040,30070,30095),(14.3,13.2,12.,11.45)),.24)
        zebra(im,a,s0,(30016,30064),lambda q:L(2,q)+.2,lambda q:g(q)-.1,4.,1.3,-1)
    else: P(lambda q:L(2,q),.24)
    # sens opposé (visible seulement près des ouvertures)
    P(lambda q:np.interp(q,np.arange(31123),T['NI'])-.95,.2); P(lambda q:np.interp(q,np.arange(31123),T['NO'])+.25,.2); P(lambda q:np.interp(q,np.arange(31123),(T['NI']-.95+T['NO']+.25)/2),.16,12.5,3.1,7.)
    im=np.clip(im+(18 if False else 0),0,255); return im
def geom(c):
    k=np.arange(c*100,c*100+101); a=np.floor((T['NO'][k]-1.9).min()); b=np.ceil((T['BR'][k]+.6).max()); return float(a),int(round((b-a)/.06))
if __name__=='__main__':
    TON=lambda im:np.clip(im,0,255).astype(np.uint8)
    for c in(249,250,251,281,285,294,301,302):
        a,n=geom(c); cv2.imwrite(D+f'rt/{c}.png',TON(synth(c,a,n))); json.dump([a,n],open(D+f'rt/{c}.json','w'))
    for c,(s0,s1) in {282:(28195,28223.5),284:(28419,28510),295:(29495,29569.5),300:(29999,30110)}.items():
        o=D+f'rt/{c}_ciel.png'
        if not os.path.exists(o): import shutil; shutil.copy(D+f'rt/{c}.png',o)
        a,n=geom(c); im=cv2.imread(o).astype(np.float32); sy=synth(c,a,im.shape[0]); s=c*100+(np.arange(2048)+.5)*PS; w=np.clip((s-s0)/1.2,0,1)*np.clip((s1-s)/1.2,0,1); w=np.repeat(w[None],im.shape[0],0); lat=a+(np.arange(im.shape[0])+.5)*RL
        if c==284: w=np.where((lat[:,None]>.4),np.clip((s-28409)/1.5,0,1)[None],w)
        w=w[...,None]; im=im*(1-w)+(sy-G0+max(G0,0))*w; cv2.imwrite(D+f'rt/{c}.png',TON(im))
