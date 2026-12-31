# repeint.py : enrobé et marquages refaits là où un ouvrage cachait la chaussée sur la photo aérienne
import sys,cv2,numpy as np; from marques import *
G_=99
Z=[((290.5,325),{2:'c'},G_),((2521,2580),{},G_),((5453,5469.5),{3:[(5448,5458),(5464,5480)]},G_),((6492.5,6520),{3:[(6480,6518)]},G_),((7506,7557),{2:'c'},G_),((7636,7679),{2:'c'},G_),((8669,8686),{3:[(8660,8678)]},G_),((9559.5,9584),{3:[(9548,9568),(9574.5,9594.5)]},G_),
((9885,9905),{1:[(9894.8,9897.8)],2:'c'},G_),((12050,12086),{3:'c',4:[(12051.8,12054.8),(12064.4,12067.4),(12077,12080)]},G_),((14298,14312),{3:'c'},'copie'),((14972,14980.5),{3:'c',4:'c'},.6),((15072,15079),{},.6),((18443,18451),{},.6),((18472,18494),{4:[(18455,18475),(18481.5,18501.5)]},.6),((18541,18553),{4:[(18533,18553)]},.6),((18571,18586),{4:[(18558,18578)]},.6),((18780,18786.5),{},.6),((18832,18890),{3:[(18822,18842),(18848,18868),(18874,18894)]},.6),((18920,18926.5),{3:[(18900,18920.3)]},.6),((19208,19219),{3:[(19184,19204),(19209.5,19229.5)]},.6),
((22302.5,22341),{0:'c',1:[(22308.4,22311.4),(22321.3,22324.3),(22334.2,22337.2)],2:'c',3:[(22303.3,22306.3),(22316,22319),(22328.5,22331.5)],4:'c'},G_),((23413,23425),{2:'c'},.5),((23427,23440),{2:'c'},.3),((23448,23463),{2:'c'},.3),((23611,23631),{2:'c'},.3),((23678,23685),{2:'c'},.4)]
ABS={14972:{0:(1.8,1.3),1:(5.0,4.52),2:(8.1,7.72),3:(11.35,11.05),4:(15.95,14.8)},22302.5:{0:(1.15,1.95),1:(4.75,5.6),2:(8.45,9.5),3:(11.75,13.2),4:(15.4,16.6)}}
DP=.025; PX=20.48
cache={}
def img(c):
    if c not in cache: cache[c]=bande(c)
    return cache[c]
def lire(s,l):
    o=np.zeros(s.shape+(3,),np.float32)
    for c in np.unique((s//100).astype(int)):
        im,a,p=img(c); k=np.nonzero((s//100).astype(int)==c)[0]
        for q in np.array_split(k,len(k)//30000+1): o[q]=cv2.remap(im,((s[q]-c*100)*im.shape[1]/100-.5).astype(np.float32)[None],((l[q]-a)/p-.5).astype(np.float32)[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
    return o
def grille(s,l): S,L_=np.meshgrid(s,l); return lire(S.ravel(),L_.ravel()).reshape(len(l),len(s),3)
def ligne_mes(k,s):  # écart mesuré entre la ligne peinte et la table + tirets
    o=np.arange(-.65,.65,.025); S=np.repeat(s[None],len(o),0); Lc=lig(k,s)[None]+o[:,None]; g=lire(S.ravel(),Lc.ravel()).reshape(len(o),len(s),3); m=g.mean(2); base=np.median(m); e=m-base; pr=e.clip(20,None)-20; w=pr.sum(1); d=(w*o).sum()/w.sum() if w.sum()>200 else 0
    on=np.abs(o-d)<.09; f=(cv2.blur(e[on].mean(0)[None].astype(np.float32),(5,1))[0]>22); col=np.median(g[on][:, f].reshape(-1,3),0) if f.sum()>8 else np.array([190,195,196.]); lar=(e[:,f].mean(1)>.45*e[:,f].mean(1).max()).sum()*.025 if f.sum()>8 else .15
    return d,f,col,min(max(lar,.12),.3)
def tirets(f,s):
    d=np.diff(np.r_[0,f.astype(int),0]); a=np.nonzero(d==1)[0]; b=np.nonzero(d==-1)[0]; q=[]
    for i,j in zip(a,b):
        if q and i-q[-1][1]<12: q[-1][1]=j
        else: q.append([i,j])
    ds=1/PX; return [(s[0]+i*ds,s[0]+j*ds) for i,j in q if (j-i)*ds>.8]
def zone(z,sp,mx):
    s0,s1=z
    s=np.arange(s0-1,s1+1,1/PX); l=np.arange(-2.2,18,DP); c0,c1=int(s0//100),int(s1//100)
    lb=min(img(c)[1]+img(c)[0].shape[0]*img(c)[2] for c in range(c0,c1+1)); la=max(img(c)[1] for c in range(c0,c1+1)); l=np.arange(max(la,-1.3),lb,DP)
    sg=np.arange(s0-14,s0-1.5,1/PX); sd=np.arange(s1+1.5,s1+14,1/PX); G=grille(sg,l); D=grille(sd,l)
    mg,md=np.median(G,1),np.median(D,1); f=lambda m:cv2.GaussianBlur(m[:,None],(1,41),0)[:,0]
    # hors marquages : on lisse en travers, sans la peinture
    def net(m):
        v=m.mean(1); r=cv2.medianBlur(v.astype(np.float32)[:,None],5)[:,0]; bg=np.array([np.percentile(v[max(0,i-28):i+29],35) for i in range(len(v))]); o=m.copy(); k=v>bg+7; o[k]=o[k]*0+ (m[~k].mean(0) if (~k).any() else m.mean(0))+0; return f(o)
    mg2,md2=net(mg),net(md); t=((s-s0)/(s1-s0)).clip(0,1)
    base=mg2[:,None]*(1-t)[None,:,None]+md2[:,None]*t[None,:,None]
    H=np.concatenate([G-mg[:,None],(D-md[:,None])],1); pe=cv2.dilate((np.abs(H.mean(2))>14).astype(np.uint8),np.ones((5,9)))>0; H[pe]=0
    n=H.shape[1]; ix=np.arange(len(s))%(2*n-2); ix=np.where(ix>=n,2*n-2-ix,ix); o=base+H[:,ix]
    rng=np.random.default_rng(int(s0)); o+=(rng.normal(0,2.2,o.shape[:2]))[...,None]
    nl=[voies(s0-12),voies(s1+12)]; N=max(nl)
    if sp: N=max(N,max(sp))
    for k in range(N+1):
        if k in sp and sp[k] is None: continue
        a=np.arange(s0-75,s0-.8,1/PX); b=np.arange(s1+.8,s1+75,1/PX); a=a[(a%35793)>=0]
        dg,fg,cg,wg=ligne_mes(k,a); dd,fd,cd,wd=ligne_mes(k,b)
        for cote in(0,1):   # écart au plus près de la zone (dernier trait)
            q=(a[-300:] if cote==0 else b[:300]); r=ligne_mes(k,q)
            if r[1].mean()>.12:
                if cote==0: dg=r[0]
                else: dd=r[0]
        near=lambda f_,m:f_[m].mean()
        pg,pd=near(fg,slice(-500,None)),near(fd,slice(0,500))
        if pg<.06 and pd<.06 and k in sp: dg=dd=0; cg=cd=np.array([185,190,191.]); wg=wd=.19; pg=pd=.1
        if pg<.06 and pd<.06: print('  ligne',k,'absente'); continue
        if pg<.06: dg,cg,wg=dd,cd,wd
        if pd<.06: dd,cd,wd=dg,cg,wg
        lc=lig(k,s)+dg*(1-t)+dd*t
        if s0 in ABS: x,y=ABS[s0][k]; lc=x+(y-x)*t
        if s0==12050 and k==4: lc=14.3+1.3*(s-12040)/50
        col=(cg+cd)/2; w=(wg+wd)/2
        if k==0 or pg>.93 and pd>.93: seg=[(s0-2,s1+2)]
        else:
            A,B=tirets(fg,a),tirets(fd,b); A=[q for q in A]; B=[q for q in B]
            if len(A)<2 or len(B)<2: seg=[(s0-2,s1+2)] if (pg+pd)/2>.7 else None
            else:
                full=lambda Q,x0,x1:[q for q in Q if q[0]>x0+.3 and q[1]<x1-.3]
                FA,FB=full(A,a[0],a[-1]),full(B,b[0],b[-1]); R=FA+FB; lon=np.median([q[1]-q[0] for q in R]); ec=[y[0]-x[0] for Q in(FA,FB) for x,y in zip(Q,Q[1:])]; P=np.median(ec) if ec else 13.
                if not FA or not FB: seg=None
                else:
                    x,y=FA[-1][0],FB[0][0]; m=max(1,round((y-x)/P)); seg=[(x+(y-x)*i/m,x+(y-x)*i/m+lon) for i in range(m+1)]
            if seg is None: seg=[(s0-2+13*i,s0+1+13*i) for i in range(int((s1-s0)/13)+1)]
        if k in sp: seg=[(s0-2,s1+2)] if sp[k]=='c' else sp[k]
        cov=np.zeros(len(s)); 
        for x,y in seg: cov=np.maximum(cov,np.clip(np.minimum(s-x,y-s)*12+.5,0,1))
        al=np.clip((w/2-np.abs(l[:,None]-lc[None]))/.03+.5,0,1)*cov[None]*.93
        us=cv2.GaussianBlur(rng.random(o.shape[:2]).astype(np.float32),(0,0),2.2); us=(us-us.mean())/us.std(); al=al*np.clip(1.02-.12*us.clip(0),.5,1)
        o=o*(1-al[...,None])+col*al[...,None]
        print('  ligne',k,'écart %.2f %.2f'%(dg,dd),'cont' if len(seg)==1 and seg[0][1]-seg[0][0]>s1-s0 else [round(q[0],1) for q in seg],'l=%.2f'%w)
    if s0==12050:   # pointe du musoir peinte en plein, puis la file de sortie
        lc=lig(3,s)+.1; w=((s-12064)/22).clip(0,1)*1.05; al=np.clip((lc[None]+w[None]-l[:,None])/.04+.5,0,1)*np.clip((l[:,None]-lc[None])/.04+.5,0,1)*.9; al*=np.clip(1-.1*us.clip(0),.5,1); o=o*(1-al[...,None])+np.array([180,185,186.])*al[...,None]
    if mx=='copie':
        x=np.arange(s0-58,s0-1,.05); v=lire(x,lig(3,x)+1.4).mean(1); v-=v.mean(); r=[(v[n:]*v[:-n]).mean() for n in range(60,120)]; P=(60+int(np.argmax(r)))*.05; n=int(np.ceil((s1-s0+2.5)/P)); print('  période chevrons',P,n)
        S=np.repeat((s-n*P)[None],len(l),0); L_=l[:,None]-lig(3,s)[None]+lig(3,s-n*P)[None]; q=lire(S.ravel(),L_.ravel()).reshape(o.shape); al=np.clip((l[:,None]-lig(3,s)[None]-.3)/.1,0,1)[...,None]; o=o*(1-al)+q*al; mx=G_
    o=o.clip(0,255).astype(np.float32); ld=np.interp
    # rive droite du revêtement refaite : au bord droit + 1 m
    lr=max(lig(min(N,4),s).max()+.55,0); 
    for c in range(c0,c1+1):
        im,a,p=img(c); W=im.shape[1]; x=np.arange(W); sc=c*100+(x+.5)*100/W; y=np.arange(im.shape[0]); lc=a+(y+.5)*p; m=(sc>s0-.5)&(sc<s1+.5)
        if not m.any(): continue
        X=np.repeat(((sc[m]-s[0])*PX)[None].astype(np.float32),len(y),0); Y=np.repeat(((lc-l[0])/DP)[:,None].astype(np.float32),m.sum(),1); q=cv2.remap(o,X,Y,cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
        al=np.clip(np.minimum(sc[m]-s0,s1-sc[m])/.5+.5,0,1)[None]*np.clip((lc+(.75 if mx==G_ else .4-lig(0,np.array([s0]))[0]))/.25,0,1)[:,None]*np.clip((lig(min(N,4),sc[m])+mx-lc[:,None])/.2,0,1)
        im=im.astype(np.float32); im[:,m]=im[:,m]*(1-al[...,None])+q*al[...,None]; cache[c]=(im.clip(0,255).astype(np.uint8),a,p); mod.add(c)
mod=set()
if __name__=='__main__':
    for z in Z: print(z[0]); zone(*z)
    for c in mod: cv2.imwrite(f'out/r{c}.png',cache[c][0])
    print(sorted(mod))
def bifurcation():
    im,a,p=img(72); W=im.shape[1]; x=np.arange(W); s=7200+(x+.5)*100/W; y=np.arange(im.shape[0]); l=a+(y+.5)*p; S,Lm=np.meshgrid(s,l); rng=np.random.default_rng(72); o=im.astype(np.float32).copy()
    G=o[:,(s>7203)&(s<7219)]; m=np.median(G[(l>1)&(l<12.5)].reshape(-1,3),0); e=G-np.median(G,1)[:,None]; e[np.abs(e.mean(2))>14]=0; ix=np.arange(W)%(2*G.shape[1]-2); ix=np.where(ix>=G.shape[1],2*G.shape[1]-2-ix,ix)
    n=m+e[:,ix]+rng.normal(0,2,o.shape[:2])[...,None]
    P={0:([7218,7222,7241],[.75,.6,-.8]),1:([7222,7248],[3.5,1.4]),2:([7224,7243,7250],[6.95,5.5,4.4]),3:([7222,7246],[9.7,7.85]),4:([7218,7221,7250],[13.3,13.2,10.5])}
    T={0:[(7215,7252)],1:[(7222.2,7225.2),(7235.2,7238.2)],2:[(7223,7226),(7229.5,7232.5),(7236,7239)],3:[(7222,7225),(7234.3,7237.3)],4:[(7215,7252)]}
    for k in P:
        lc=np.interp(s,*P[k]); w=.3 if k==2 else .21; cov=np.zeros(W)
        for u,v in T[k]: cov=np.maximum(cov,np.clip(np.minimum(s-u,v-s)*12+.5,0,1))
        al=(np.clip((w/2-np.abs(Lm-lc[None]))/.04+.5,0,1)*cov[None]*.9)[...,None]; n=n*(1-al)+np.array([186,192,193.])*al
    al=np.clip((S-7221.2)/.4,0,1)*np.clip((7240.2+(Lm+.8)*.72-S)/.2,0,1)*np.clip((Lm-np.interp(s,*P[0])[None]+.35)/.2,0,1)
    o=o*(1-al[...,None])+n*al[...,None]
    q=(s>7264)&(s<7271.5); r=(l>1.2)&(l<9); v=np.arange(W)[(s>7272.5)&(s<7281)]; src=v[(np.arange(q.sum())%len(v))]; d=o[np.ix_(r,q)]; b=np.clip(np.minimum(s[q]-7264,7271.5-s[q])/.5,0,1)[None,:,None]; d2=o[np.ix_(r,src)]; o[np.ix_(r,q)]=d*(1-b)+d2*b
    cv2.imwrite('out/r72.png',o.clip(0,255).astype(np.uint8))
if __name__=='__main__': bifurcation()
