# chaussée 31000 → 33212 (et tunnel de Fourvière) : orthophoto là où elle est propre, enrobé + lignes relevées ailleurs
import cv2,json,numpy as np,os,sys
import route8 as R8; from route8 import enrobe,peindre,zebra,G0; from voies9 import L,NOSE; from ortho import sample,frame; from tab9 import G
D='/home/claude/lyon9/'; T=dict(np.load(D+'tables.npz')); PS=100/2048; RL=.06; N_=np.arange(len(T['hS'])); t=lambda k,q:np.interp(q,N_,T[k]); os.makedirs(D+'rt',exist_ok=True); F0=33420
def face(s): return (s>=31736)&(s<33330)
def geom(c):
    q=np.arange(c*100,min(c*100+101,len(N_)-1)); f=face(q); lo=np.where(f,T['NO'][q]-1.9,T['BL'][q]-1.); return float(np.floor(lo.min())),int(round((np.ceil((T['BR'][q]+.6).max())-np.floor(lo.min()))/RL))
OR=[(31158,31209,-6.2,8.4),(31258,31286.5,.2,10),(31294,31322,.2,12),(31379,31411,-3.2,6.8),(31425,31495,-1.6,7.2),(31538,31600,.8,7.4)]   # orthophoto gardée
EX=[(31156,31169,4.1,7.7),(31190,31199,-4.6,-.6),(31293,31301,2.2,5.4),(31399,31404,-3,1)]   # véhicules et ombres
def lignes(im,a,s0):
    P=lambda f,w,*q,**k: peindre(im,a,s0,f,w,*q,**k); si=lambda c,v:np.where(c,v,99.); s=s0+(np.arange(2048)+.5)*PS; ph=7.
    # rives
    P(lambda q:si((q<31140)|(q>NOSE),L(0,q)-.03),.22); P(lambda q:si((q>31140)&(q<NOSE+8),np.interp(q,(31140,31150,31175,31205,31215),(-1,-3,-5.5,-6.1,-6.3))),.22)
    P(lambda q:si((q<31328)|(q>31432)&(q<31722),np.interp(q,N_,T['SR'])+.03),.22); P(lambda q:si((q>=31332)&(q<31366),L(1,q)),.22); P(lambda q:si((q>=31748),np.interp(q,N_,T['SR'])+.03),.22)
    # bifurcation de gauche
    P(lambda q:si((q>31145)&(q<31157),L(1,q)),.25,6.25,2.9,1.); P(lambda q:si((q>=31157)&(q<31345),L(1,q) if q.min()<NOSE else L(0,q)),.2) if False else None
    P(lambda q:si((q>=31157)&(q<NOSE),L(1,q)),.2); P(lambda q:si((q>=31157)&(q<NOSE+12),np.interp(q,(31157,31205,31217),(1.1,-.35,-.75))),.2); zebra(im,a,s0,(31157,31203),lambda q:np.interp(q,(31157,31205),(1.1,-.3)),lambda q:np.interp(q,(31157,31205),(1.35,1.4)),.7,.7)
    # axes de files
    P(lambda q:si((q<31130),L(1,q)),.17,12.5,3.1,3.); P(lambda q:si((q<31000),L(2,q)),.17,12.5,3.1,3.); P(lambda q:si((q>31000)&(q<31133),L(2,q)),.25,6.25,2.9,1.)
    P(lambda q:si((q>31145)&(q<NOSE),L(2,q)),.17,12.5,3.1,9.); P(lambda q:si((q>NOSE)&(q<31272),L(1,q)),.17,12.5,3.1,9.); P(lambda q:si((q>31272)&(q<31331),L(1,q)),.2); P(lambda q:si((q>31290)&(q<31332),L(1,q)+np.interp(q,(31290,31331),(.0,1.7))),.2); zebra(im,a,s0,(31292,31331),lambda q:L(1,q),lambda q:L(1,q)+np.interp(q,(31290,31331),(.0,1.7)),.7,.7)
    # insertion sur la M6 : musoir peint puis troisième file
    P(lambda q:si((q>31640)&(q<31716),L(0,q)),.2); P(lambda q:si((q>31712)&(q<31772),L(0,q)),.25,3.125,1.5,.4)
    P(lambda q:si((q>31772),L(1,q)),.17,12.5,3.1,3.); P(lambda q:si((q>31737)&(q<31772),np.interp(q,(31738,31748,31758,31772),(.4,2.1,3.95,4.95))),.17,12.5,3.1,3.); P(lambda q:si((q>31737)&(q<31772),np.interp(q,(31738,31748,31758,31772),(-3.2,-1.5,.35,1.28))),.2)
    P(lambda q:si((q>31772)&(q<31940),L(2,q)),.25,6.25,2.9,1.)
    P(lambda q:si((q>32868)&(q<32922),L(2,q)),.2); P(lambda q:si((q>32876)&(q<32922),L(2,q)+np.interp(q,(32876,32920),(1.7,.1))),.2); zebra(im,a,s0,(32870,32918),lambda q:L(2,q)+.1,lambda q:L(2,q)+np.interp(q,(32868,32920),(2.4,.1)),3.4,1.4,-1); P(lambda q:si((q>32922)&(q<33052),L(2,q)),.25,6.25,2.9,1.)
    # bandes d'alerte avant le tunnel
    for u in(33133,33139,33143.5,33170,33174,33180,33185):
        j=int((u-s0)/PS); 
        if 0<=j<2040: l0=int((1.3-a)/RL);l1=int((8.1-a)/RL); im[l0:l1,j:j+8]=im[l0:l1,j:j+8]*.45+205*.55
    # chaussée d'en face
    NI=lambda q:np.interp(q,N_,T['NI']); NO=lambda q:np.interp(q,N_,T['NO']); f=lambda q,v:np.where(face(q),v,99.)
    P(lambda q:f(q,NI(q)-.03),.22); P(lambda q:f(q,NO(q)+.03),.22); P(lambda q:f(q,NI(q)-3.35),.17,12.5,3.1,7.); P(lambda q:f(q,si((q<31950),NI(q)-6.75)),.25,6.25,2.9,2.); P(lambda q:f(q,si((q>32990)&(q<33330),NI(q)-6.8)),.17,12.5,3.1,7.)
def synth(c,a,n):
    im=enrobe(n,c); s=c*100+(np.arange(2048)+.5)*PS; lat=a+(np.arange(n)+.5)*RL
    for k in range(3):
        for e in(-.85,.85): cc=(L(k,s)+L(k+1,s))/2+e; ok=cc<np.interp(s,N_,T['SR'])-.5; im-=((3.6*np.exp(-((lat[:,None]-cc[None])/.38)**2))*ok[None])[...,None]
    sr=np.interp(s,N_,T['SR']); w=np.clip((lat[:,None]-sr[None]-.25)/.3,0,1)[...,None]; im=im-w*9   # bande dérasée plus sombre, salie
    lignes(im,a,c*100); return im
def main(cs):
    for c in cs:
        a,n=geom(c); im=synth(c,a,n); s=c*100+(np.arange(2048)+.5)*PS; l=a+(np.arange(n)+.5)*RL
        if 310<=c<317:
            X,Z,tx,tz=frame(G,s); o=sample(X[None]-tz[None]*l[:,None],Z[None]+tx[None]*l[:,None],1).astype(np.float32); g=o.mean(2); w=np.zeros((n,2048),np.float32)
            for u,v,p,q in OR: w=np.maximum(w,np.clip((s-u)/2.5,0,1)[None]*np.clip((v-s)/2.5,0,1)[None]*np.clip((l-p)/.4,0,1)[:,None]*np.clip((q-l)/.4,0,1)[:,None])
            for u,v,p,q in EX: w*=1-np.clip((s-u)/1.2,0,1)[None]*np.clip((v-s)/1.2,0,1)[None]*np.clip((l-p)/.3,0,1)[:,None]*np.clip((q-l)/.3,0,1)[:,None]
            r=(g>60)&(g<125)&(l[:,None]>1.8)&(l[:,None]<5); m=float(np.median(g[r])) if r.sum()>9999 else G0; o+=G0-m; print(c,'ortho',round(m,1),round(G0,1)); im=im*(1-w[...,None])+o*w[...,None]
        cv2.imwrite(D+f'rt/{c}.png',np.clip(im,0,255).astype(np.uint8)); json.dump([a,n],open(D+f'rt/{c}.json','w'))
if __name__=='__main__': main([int(q) for q in sys.argv[1:]] or list(range(309,336)))
