# chaussée 34600 → 35793 : orthophoto là où elle est propre, enrobé + lignes relevées ailleurs
import cv2,json,numpy as np,os,sys
import route8 as R8; from route8 import enrobe,peindre,zebra,G0; from voies10 import L; from ortho import sample,frame; from tab10 import G
D='/home/claude/lyon10/'; T=dict(np.load(D+'tables.npz')); PS=100/2048; RL=.06; N_=np.arange(len(T['hS'])); t=lambda k,q:np.interp(q,N_,T[k]); os.makedirs(D+'rt',exist_ok=True); F0=33420
def face(s): return s>=35040
def geom(c):
    q=np.arange(c*100,min(c*100+101,len(N_)-1)); f=face(q); lo=np.where(f,T['NO'][q]-1.9,T['BL'][q]-1.); return float(np.floor(lo.min())),int(round((np.ceil((T['BR'][q]+.6).max())-np.floor(lo.min()))/RL))
OR=[(35066,35535,.75,40.)]   # orthophoto gardée de notre côté
EX=[(35083.5,35092.5,1.6,5.2),(35091,35101,.5,12),(35101.5,35109,5.2,8.8),(35123.5,35132,1.,8.6),(35134.5,35142.5,4.3,8.),(35148.5,35156,1.,4.6),(35166.5,35173,4.4,8.),(35177,35184,1.,4.6),(35196,35205,.8,4.6),(35202,35210,3.8,8.2),(35227,35236,.7,8.2),(35253.5,35260.5,4.6,8.2),(35267,35275,1.,4.9),(35269.5,35277,7.8,11.8),(35297,35304,7.8,11.8),(35184,35199,7.9,14.),(35064,35078,9.4,17.),(35109,35117,9.4,12.),(35304,35311,1.,4.6),(35318.5,35327,8.7,14.),(35340,35346,-2,18),(35411,35420,1.,4.6),(35447,35453,-1,9),(35455.5,35460.5,-1,14),(35462.5,35470,5.,8.4),(35488,35496.5,1.4,5.),(35509,35517,9.2,13.4),(35528,35540,8.6,16.)]
OB={}
def lignes(im,a,s0):
    P=lambda f,w,*q,**k: peindre(im,a,s0,f,w,*q,**k); si=lambda c,v:np.where(c,v,99.)
    P(lambda q:L(0,q)-.03,.22); SRl=lambda q:np.interp(q,N_,T['SR'])+.03
    P(lambda q:si((q<35062)|(q>35084)&(q<35331)|(q>35333)&(q<35519),SRl(q)),.22); P(lambda q:si(q>35521,L(2,q)+.08),.22)
    P(lambda q:si((q<35430)|(q>35524),L(1,q)),.17,12.5,3.1,3.) if s0<35000 or s0>=35500 else P(lambda q:si(q<35430,L(1,q)),.15,4.5,3.,1.); P(lambda q:si((q>=35430)&(q<=35524),L(1,q)),.17)
    P(lambda q:si((q>35166)&(q<35303),L(2,q)),.25,6.25,2.9,1.); P(lambda q:si((q>=35303)&(q<35331),L(2,q)),.22); P(lambda q:si((q>35460)&(q<35493),L(2,q)),.25,6.25,2.9,1.); P(lambda q:si((q>=35493)&(q<35519),L(2,q)),.22)
    # sortie juste après le tunnel : zébra du musoir
    P(lambda q:si((q>35062)&(q<35081),L(2,q)),.22); P(lambda q:si((q>35072)&(q<35083),L(2,q)+(q-35072)*.13),.2); zebra(im,a,s0,(35073,35083),lambda q:L(2,q),lambda q:L(2,q)+(q-35072)*.13,.7,.5)
    P(lambda q:si((q>35312)&(q<35333),L(2,q)+(q-35312)*.075),.2); zebra(im,a,s0,(35313,35332),lambda q:L(2,q),lambda q:L(2,q)+(q-35312)*.075,.7,.6); P(lambda q:si((q>35500)&(q<35520),L(2,q)+(q-35500)*.03),.2)
    NI=lambda q:np.interp(q,N_,T['NI']); NO=lambda q:np.interp(q,N_,T['NO']); f=lambda q,v:np.where(face(q),v,99.)
    P(lambda q:f(q,NI(q)-.03),.22); P(lambda q:f(q,NO(q)+.03),.22); P(lambda q:f(q,NI(q)-3.35),.17,12.5,3.1,7.); P(lambda q:f(q,si((q<35125),NI(q)-6.8)),.17,12.5,3.1,7.); P(lambda q:f(q,si((q>35200)&(q<35372),NI(q)-6.9)),.25,6.25,2.9,2.); P(lambda q:f(q,si((q>=35372)&(q<35402),NI(q)-6.9)),.22)
    zebra(im,a,s0,(35142,35200),lambda q:NO(q)+.1,lambda q:NI(q)-6.9,3.4,1.4,-1); P(lambda q:f(q,si((q>35140)&(q<35200),NI(q)-6.9)),.2)
def synth(c,a,n):
    im=enrobe(n,c); s=c*100+(np.arange(2048)+.5)*PS; lat=a+(np.arange(n)+.5)*RL
    for k in range(3):
        for e in(-.85,.85): cc=(L(k,s)+L(k+1,s))/2+e; ok=cc<np.interp(s,N_,T['SR'])-.5; im-=((3.6*np.exp(-((lat[:,None]-cc[None])/.38)**2))*ok[None])[...,None]
    sr=np.interp(s,N_,T['SR']); w=np.clip((lat[:,None]-sr[None]-.25)/.3,0,1)[...,None]; im=im-w*9   # bande dérasée plus sombre, salie
    lignes(im,a,c*100); return im
def main(cs):
    for c in cs:
        a,n=geom(c); im=synth(c,a,n); s=c*100+(np.arange(2048)+.5)*PS; l=a+(np.arange(n)+.5)*RL
        if 350<=c<356:
            X,Z,tx,tz=frame(G,s); o=sample(X[None]-tz[None]*l[:,None],Z[None]+tx[None]*l[:,None],1).astype(np.float32); g=o.mean(2); w=np.zeros((n,2048),np.float32)
            for u,v,p,q in OR: w=np.maximum(w,(l[:,None]<np.interp(s,N_,T['BR'])[None]+.5)*np.clip((s-u)/2.5,0,1)[None]*np.clip((v-s)/2.5,0,1)[None]*np.clip((l-p)/.4,0,1)[:,None]*np.clip((q-l)/.4,0,1)[:,None])
            for u,v,p,q in EX: w*=1-np.clip((s-u)/1.2,0,1)[None]*np.clip((v-s)/1.2,0,1)[None]*np.clip((l-p)/.3,0,1)[:,None]*np.clip((q-l)/.3,0,1)[:,None]
            r=(g>60)&(g<125)&(l[:,None]>1.8)&(l[:,None]<5); m=float(np.median(g[r])) if r.sum()>9999 else G0; mm=np.array([np.median(o[...,k][r]) for k in range(3)],np.float32); ref=enrobe(64,1).reshape(-1,3).mean(0); o+=(ref-mm); print(c,'ortho',round(m,1),round(G0,1)); im=im*(1-w[...,None])+o*w[...,None]
        cv2.imwrite(D+f'rt/{c}.png',np.clip(im,0,255).astype(np.uint8)); json.dump([a,n],open(D+f'rt/{c}.json','w'))
if __name__=='__main__': main([int(q) for q in sys.argv[1:]] or list([350,351,352,353,354,355,356,357]))
