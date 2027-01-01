# repeint87.py : redresse les lignes peintes (et la table des files) là où l'axe relevé faisait un crochet sous un ouvrage
import sys; sys.path[:0]=['/home/claude/audit']
from redresse import *
mq.V87=0
Z=[(35784,35855),(284,326),(2518,2582),(7490,7562),(9884,9906),(14285,14318),(18565,18598),(21818,21860),(24350,24378),(24436,24482),(24884,24932),(28214,28264),(28336,28428),(29560,29602),(29912,29942),(29995,30012),(33184,33240),(35038,35096),(35530,35562)]
F=np.load('/home/claude/audit/limfin.npz'); N=35793; files={}; LI2=mq.LI.copy(); HIDE={(29912,1),(28336,2)}; ONLY={(28214,28264):(0,1),(14285,14318):(0,1,2),(29560,29622):(0,)}
def fin(k,S,sg,Lg):      # position peinte colonne par colonne (10 cm), sans lisser les marches
    l=suivi(k,S[0],S[-1]+.05,.95,.1,.25)[1]; l=np.r_[l,np.full(max(0,len(S)-len(l)),np.nan)][:len(S)]; lo=np.full(len(S),9.)
    for o in np.arange(-1.5,1.51,.5): lo=np.minimum(lo,np.abs(l-np.interp(S+o,sg,Lg)))
    ok=~np.isnan(l)&(lo<.14); g=np.interp(S,sg,Lg)
    if ok.sum()<5 or ok.mean()<.8: return g
    x=np.nonzero(ok)[0]; l=np.interp(np.arange(len(S)),x,l[x]); return np.array([np.median(l[max(0,j-1):j+2]) for j in range(len(l))])
def traite(a,b,SEUL=None):
    SEUL=SEUL or ONLY.get((a,b)); n=max(mq.voies(a%N),mq.voies(b%N)); S=np.arange(a-1,b+1.05,.1); q=(S%N).astype(int); dl={}; sr={}
    for k in range(n+1):
        if (a,k) in HIDE: continue
        if SEUL and k not in SEUL: sr[k]=mq.lig(k,S%N); dl[k]=np.zeros(len(S)); continue
        s,L,T,ok=cible(k,a,b)
        if T is None: continue
        d=L-T; 
        if np.abs(d[(s>=a)&(s<=b)]).max()>1.05: print('   ligne',k,'écart',round(float(np.abs(d).max()),2),'ignorée'); continue
        sr[k]=fin(k,S,s,L); dl[k]=np.where((S>=a)&(S<=b),sr[k]-np.interp(S,s,T),0)
    for k in range(n+1):
        if k not in dl and dl:
            j=min(dl,key=lambda x:abs(x-k)); dl[k]=np.interp(S+(4 if a==24184 else 0),S,dl[j]); sr[k]=mq.lig(k,S%N); print('   ligne',k,'suit',j)
    K=sorted(dl); T=np.array([sr[k]-dl[k] for k in K]); R=np.array([sr[k] for k in K]); T[0]=np.maximum(T[0],F['G'][q]+.2); T[-1]=np.minimum(T[-1],F['D'][q]-.2)
    for i in(0,-1): T[i]=np.where(np.abs(R[i]-T[i])>1.1,R[i],T[i])
    print(a,b,{k:round(float(np.abs(R[i]-T[i]).max()),2) for i,k in enumerate(K)})
    for c in sorted({int(x//100) for x in S%N}):
        if c not in files: files[c]=[x if i else x.copy() for i,x in enumerate(mq.bande(c))]
        im,l0,p=files[c]; H,W=im.shape[:2]; sc=c*100+(np.arange(W)+.5)*100/W; x=sc+(N if b>N and c<100 else 0); m=(x>S[0])&(x<S[-1])
        if not m.any(): continue
        y=l0+(np.arange(H)+.5)*p; my=np.empty((H,m.sum()),np.float32); xs=np.nonzero(m)[0]
        for j,i in enumerate(xs):
            u=int(round((x[i]-S[0])/.1)); u=min(max(u,0),len(S)-1); t=list(T[:,u]); r=list(R[:,u])
            my[:,j]=(y+np.interp(y,[t[0]-1.1]+t+[t[-1]+1.1],[0]+[v-w for v,w in zip(r,t)]+[0],left=0,right=0)-l0)/p-.5
        im[:,m]=cv2.remap(im,np.repeat(xs[None].astype(np.float32),H,0),my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    for k_i,k in enumerate(K):
        for i in range(LI2.shape[1]):
            s=5+10*i; x=s+(N if b>N and s<5000 else 0)
            if S[0]<x<S[-1]: LI2[k,i]-=np.interp(x,S,R[k_i]-T[k_i])
Z[Z.index((29560,29602))]=(29560,29622)
for z in Z+[(31528,31554),(31308,31334,(0,2)),(18156,18180,(0,)),(14964,14990,(0,3)),(35119,35143,(0,1)),(35194,35216,(0,1,2)),(24990,25010,(3,)),(24108,24124,(2,))]: traite(*z)
for c,(im,_,_) in files.items(): cv2.imwrite(f'/home/claude/l87/out/r{c}.png',im)
print(sorted(files)); np.save('/home/claude/l87/LI2.npy',LI2)
mq.V87=1
# 31 118 → 31 170 : rive droite au portail de la Duchère, dessinée en pointe ; on la refait d'un trait
im,l0,p=mq.bande(311); H,W=im.shape[:2]; im=im.astype(np.float32); s=31100+(np.arange(W)+.5)*100/W; y=l0+(np.arange(H)+.5)*p
s_,l_=suivi(2,31100,31117); a=np.nanmedian(l_); b=np.nanmedian(suivi(3,31172,31180)[1]); print('rive',a,b)
g=lambda x:x*x*(3-2*x); lc=a+(b-a)*g(((s-31119)/53).clip(0,1)); m=(s>31118.5)&(s<31171.5)
i0=np.nonzero(m)[0]; rng=np.random.default_rng(3); base=np.median(im[(y>4)&(y<6.2)][:,(s>31103)&(s<31117)].reshape(-1,3),0)
# sol refait à droite de la dernière ligne de tirets
haut=np.interp(s,[31118,31130,31140,31172],[a-.5,a-.55,lc[np.searchsorted(s,31140)]-1.15,b-1.2]); M=((y[:,None]>haut[None])&m[None]).astype(np.float32); M=cv2.GaussianBlur(M,(9,9),0); tex=base+cv2.GaussianBlur(rng.normal(0,9,im.shape).astype(np.float32),(0,0),1.1)
im=im*(1-M[...,None])+tex*M[...,None]; al=np.clip((.10-np.abs(y[:,None]-lc[None]))/.03+.5,0,1)*((s>31116)&(s<31174))[None]*.9; im=im*(1-al[...,None])+np.array([182,188,190.])*al[...,None]
cv2.imwrite('/home/claude/l87/out/r311.png',im.clip(0,255).astype(np.uint8))

# ——— tracés refaits à la main : courbe lisse en repère monde entre deux points mesurés
def courbe(a,la,b,lb,pa=0.,pb=0.):     # pa, pb : pente latérale des lignes peintes aux deux bouts
    S=np.arange(a,b+.01,.1); e=np.array([a-4.,a,b,b+4.]); W=point(e,[la-4*pa,la,lb,lb+4*pb]); H=b-a; v0=(W[1]-W[0])/4; v1=(W[3]-W[2])/4; t=((S-a)/H)[:,None]
    h=(2*t**3-3*t**2+1)*W[1]+(t**3-2*t**2+t)*v0*H+(-2*t**3+3*t**2)*W[2]+(t**3-t**2)*v1*H; P,D=axe(S); N_=np.stack([-D[:,1],D[:,0]],1); o=[]
    for i in range(len(S)):
        q=h-P[i]; e=q@D[i]; j=np.argsort(e); o.append(np.interp(0,e[j],(q@N_[i])[j]))
    return S,np.array(o)
rg=np.random.default_rng(5)
def sur(a,b,f):
    for c in sorted({int((a%N)//100),int((b%N)//100)}):
        im,l0,p=mq.bande(c); im=im.astype(np.float32); H,W=im.shape[:2]; s=c*100+(np.arange(W)+.5)*100/W; y=l0+(np.arange(H)+.5)*p; im=f(im,s,y); cv2.imwrite(f'/home/claude/l87/out/r{c}.png',im.clip(0,255).astype(np.uint8))
def efface(a,b,S,l0_,l1_,voie):       # enrobé repris à côté (voie : bande latérale saine)
    def f(im,s,y):
        m=(s>a)&(s<b); lo=np.interp(s,S,l0_); hi=np.interp(s,S,l1_); M=(np.clip(np.minimum(y[:,None]-lo,hi-y[:,None])/.06+.5,0,1)*np.clip(np.minimum(s-a,b-s)/.4,0,1)[None]*m[None]).astype(np.float32)
        z=im[(y>voie[0])&(y<voie[1])]; base=np.median(z,0); base=cv2.blur(base[None],(81,1))[0]; n=cv2.GaussianBlur(rg.normal(0,10,im.shape[:2]).astype(np.float32),(0,0),1.)[...,None]
        return im*(1-M[...,None])+(base[None]+n)*M[...,None]
    sur(a,b,f)
def peins(S,l,w=.2,w2=None,seg=None,col=(184,190,192)):
    def f(im,s,y):
        lc=np.interp(s,S,l); ww=np.interp(s,S,np.linspace(w,w if w2 is None else w2,len(S))); cov=((s>S[0])&(s<S[-1])).astype(float)
        if seg: cov=np.max([np.clip(np.minimum(s-u,v-s)*12+.5,0,1) for u,v in seg],0)
        al=(np.clip((ww/2-np.abs(y[:,None]-lc))/.03+.5,0,1)*cov*.92)[...,None]; return im*(1-al)+np.array(col,np.float32)*al
    sur(S[0],S[-1],f)
mq.V87=1
# pont de la bretelle après le péage : trois lignes décalées de 80 cm au raccord de deux photos
for la,lb,seg,v in [(.41,1.24,None,(1.8,3.4)),(4.13,4.95,[(24184.7,24187.7),(24197.7,24200.7)],(2,3.6)),(7.64,8.47,None,(5.6,7.2))]:
    S,l=courbe(24176,la,24212,lb); efface(24176,24212,S,np.full(len(S),la-.32),np.full(len(S),lb+.30),v); peins(S,l,.2 if seg is None else .15,seg=seg)
# portail de la Duchère
S,l=courbe(31112,8.18,31178,7.99); old=8.185+(8.016-8.185)*((S-31119)/53).clip(0,1); l=(l+old)/2; efface(31112,31178,S,np.minimum(l,old)-.3,np.maximum(l,old)+.3,(5.4,7.4)); peins(S,l,.2)
# musoir au sortir de Fourvière
S,l=courbe(35055,9.02,35098,9.0); efface(35055,35098,S,np.minimum(l,8.7)-.45,np.full(len(S),11.6),(6.2,8.0)); peins(S,l,.2)
# pointe peinte avant l'entrée du tunnel de Caluire
S,l=courbe(24414,8.36,24447,7.62); efface(24415,24446.4,S,np.minimum(l,8.)-.5,l+1.9,(5.6,7.0)); peins(S,l+np.linspace(.70,.10,len(S)),1.4,.16)
S=np.arange(31535,31542,.1); efface(31535.4,31540.6,S,np.full(len(S),6.1),np.full(len(S),7.0),(3.5,5.5)); S=np.arange(31535,31540,.1); peins(S,np.linspace(7.41,7.25,len(S)),.2)
