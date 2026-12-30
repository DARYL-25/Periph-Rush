# pose de chaque photo de rue : d'abord sur la vue aérienne, puis de proche en proche sur les photos déjà calées
from fac4 import *
import pickle,sys
S0,S1,Y1=330.,1700.,36.; COLS=['b9db','d2b8','ddd9','b37a','7820','9505']
RP={'9505':(0,0)}  # roulis a priori
def liste():
    L=[]
    for c in COLS:
        q=sorted([o for o in R if o['col'].startswith(c) and S0-5<o['s']<S1 and 13.5<o['l']<33],key=lambda o:o['s']); last=-99
        for o in q:
            if o['s']-last>=3.5: L.append(o); last=o['s']
    return L
def aerien():
    f=D+'ref_aer.npz'
    if os.path.exists(f): z=np.load(f); return z['A'],z['ok']
    P=[ref(a,min(a+50,S1),Y1,RES_) for a in np.arange(S0,S1,50)]; A=np.hstack([p[0] for p in P]); ok=np.hstack([p[1] for p in P]); np.savez_compressed(f,A=A,ok=ok); return A,ok
def libre(o,c,Bo,co,s0,s1,rayon=8.):
    "cale o sur la photo voisine Bo déjà calée, écarts de départ importants permis"
    im=get(o,'hd'); W,H=im.shape[1],im.shape[0]; g=np.median(ysol(np.arange(s0,s1,RES_))); prior=c.copy(); A=rect(Bo,co,s0,s1,Y1,RES_); ka,da=SI.detectAndCompute(gris(A),None); info=(0,99)
    for n in range(4):
        B=rect(im,c,s0,s1,Y1,RES_); kb,db=SI.detectAndCompute(gris(B),None)
        if db is None or da is None: break
        m=cv2.FlannBasedMatcher(dict(algorithm=1,trees=4),dict(checks=60)).knnMatch(db,da,k=2); lim=rayon if n==0 else 1.2
        z=[q[0] for q in m if len(q)>1 and q[0].distance<.78*q[1].distance]; z=[r for r in z if np.hypot(*(np.array(kb[r.queryIdx].pt)-ka[r.trainIdx].pt))*RES_<lim]
        if len(z)<20: break
        P=np.array([kb[r.queryIdx].pt for r in z]);Q=np.array([ka[r.trainIdx].pt for r in z]); Hm,ok=cv2.findHomography(P,Q,cv2.RANSAC,4.)
        if Hm is None or ok.sum()<16: break
        ok=ok.ravel()>0; P=P[ok];Q=Q[ok]; X3,_,Z3=pts(s0+Q[:,0]*RES_,0); Y3=g-.3+(A.shape[0]-1-Q[:,1])*RES_
        xb,_,zb=pts(s0+P[:,0]*RES_,0); yb=g-.3+(A.shape[0]-1-P[:,1])*RES_; u,v=proj(c,xb,yb,zb,W,H)
        def f(p):
            uu,vv=proj(p,X3,Y3,Z3,W,H); du=(uu-u+W/2)%W-W/2; return np.r_[np.c_[du,vv-v].ravel()/12,(p-prior)/np.array([1.5,.6,1.5,.15,.2,.2])*1.5]
        r=so.least_squares(f,c,loss='soft_l1',x_scale=[1,1,1,.02,.02,.02]); c=r.x; info=(int(ok.sum()),round(float(np.median(np.abs(f(c)[:-6]))*12),1))
    return c,info
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    L=liste(); print(len(L),flush=True)
    with ThreadPoolExecutor(5) as ex: ex.map(lambda o:get(o,'hd') is None,[]) 
    def dl(o):
        try: get(o,'hd'); return 1
        except Exception: return 0
    with ThreadPoolExecutor(4) as ex: print(sum(ex.map(dl,L)),flush=True)
    A,ok=aerien(); FP=D+'poses.pkl'; P=pickle.load(open(FP,'rb')) if os.path.exists(FP) else {}
    def fen(o): a=max(S0,round(o['s']-20)); return a,min(S1,a+40)
    for o in L:
        if o['id'] in P or o['col'][:4]=='9505' or get(o,'hd') is None: continue
        a,b=fen(o); i,j=int(round((a-S0)/RES_)),int(round((b-S0)/RES_)); c=cam0(o); c[5]+=np.radians(2.4)
        try: c1,i1=cale(o,A[:,i:j],ok[:,i:j],a,b,Y1,c,c)
        except Exception as e: print('ERR',repr(e)[:80]); continue
        good=i1[0]>=22 and i1[1]<4.5; print(o['col'][:4],round(o['s']),i1,'+' if good else '-',np.degrees((c1-c)[3:]).round(1),flush=True)
        if good: P[o['id']]=(c1,i1,'aer')
    pickle.dump(P,open(FP,'wb')); by={o['id']:o for o in L}
    for t in range(12):
        n=0
        for o in L:
            if o['id'] in P or get(o,'hd') is None: continue
            v=sorted([q for q in P if abs(by[q]['s']-o['s'])<14],key=lambda q:abs(by[q]['s']-o['s'])+abs(by[q]['l']-o['l'])*.5+(0 if by[q]['col']==o['col'] else 4))[:2+(t>2)]
            a,b=fen(o); c=cam0(o); c[5]+=np.radians(0 if o['col'][:4]=='9505' else 2.4); best=None
            for q in v:
                try: c1,i1=libre(o,c,get(by[q],'hd'),P[q][0],a,b,9 if o['col'][:4]=='9505' else 4)
                except Exception as e: print('ERR',repr(e)[:80]); continue
                if i1[0]>=30 and i1[1]<5 and(best is None or i1[0]>best[1][0]): best=(c1,i1,q)
            if best: P[o['id']]=best; n+=1; print(t,o['col'][:4],round(o['s']),best[1],np.degrees((best[0]-c)[3:]).round(1),flush=True)
        pickle.dump(P,open(FP,'wb')); print('tour',t,n,len(P),'/',len(L),flush=True)
        if n==0: break
