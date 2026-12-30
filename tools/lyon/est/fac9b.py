from t10 import *
import itertools
FP=D+'poses.pkl'; P=pickle.load(open(FP,'rb')); by={o['id']:o for o in liste()}; A,okA=aerien()
FL=lambda db,da: cv2.FlannBasedMatcher(dict(algorithm=1,trees=4),dict(checks=80)).knnMatch(db,da,k=2)
def raffine(o,c,cib,s0,s1,rays=(9,3,1.2,.8),pr=(3,.8,3,.25,.12,.12)):
    im=get(o,'hd'); W,H=im.shape[1],im.shape[0]; g=np.median(ysol(np.arange(s0,s1,RES_))); prior=c.copy(); info=(0,99)
    for ray in rays:
        B=rect(im,c,s0,s1,Y1,RES_); kb,db=SI.detectAndCompute(gris(B),None); PP=[];QQ=[]
        for ka,da in cib:
            z=[q[0] for q in FL(db,da) if len(q)>1 and q[0].distance<.82*q[1].distance]; z=[r for r in z if np.hypot(*(np.array(kb[r.queryIdx].pt)-ka[r.trainIdx].pt))*RES_<ray]; PP+=[kb[r.queryIdx].pt for r in z];QQ+=[ka[r.trainIdx].pt for r in z]
        if len(PP)<14: return c,(0,99)
        p_=np.array(PP);q_=np.array(QQ); Hm,ok=cv2.findHomography(p_,q_,cv2.RANSAC,6. if ray>2 else 4.)
        if Hm is None or ok.sum()<12: return c,(0,99)
        ok=ok.ravel()>0; p_=p_[ok];q_=q_[ok]; hh=A.shape[0]; X3,_,Z3=pts(s0+q_[:,0]*RES_,0); Y3=g-.3+(B.shape[0]-1-q_[:,1])*RES_; xb,_,zb=pts(s0+p_[:,0]*RES_,0); yb=g-.3+(B.shape[0]-1-p_[:,1])*RES_; u,v=proj(c,xb,yb,zb,W,H)
        def f(p): uu,vv=proj(p,X3,Y3,Z3,W,H); du=(uu-u+W/2)%W-W/2; return np.r_[np.c_[du,vv-v].ravel()/8,(p-prior)/np.array(pr)]
        r=so.least_squares(f,c,loss='soft_l1',x_scale=[1,1,1,.02,.02,.02]); c=r.x; info=(int(ok.sum()),round(float(np.median(np.abs(f(c)[:-6]))*8),1))
    return c,info
def cibles(o,s0,s1):
    i,j=int(round((s0-S0)/RES_)),int(round((s1-S0)/RES_)); C=[]
    if okA[:,i:j].mean()>.1: C.append(SI.detectAndCompute(gris(A[:,i:j]),cv2.erode(okA[:,i:j].astype(np.uint8),np.ones((9,9)))*255))
    for q in sorted([q for q in P if abs(by[q]['s']-o['s'])<27],key=lambda q:abs(by[q]['s']-(o['s']-4)))[:3]: C.append(SI.detectAndCompute(gris(rect(get(by[q],'hd'),P[q][0],s0,s1,Y1,RES_)),None))
    return [x for x in C if x[1] is not None and len(x[0])>20]
if __name__=='__main__':
    last=None; import collections; LQ=[(i,Q[i]) for i in [7,6,5,4,3,2,1,47,46,45,44,43,42,41,40,35,36,34,52,53,54,55,65,64,13,14,22]]
    for i,o in LQ:
        if o['id'] in P: continue
        s0=max(S0,round(o['s']-24));s1=min(S1,s0+40); C=cibles(o,s0,s1); best=None
        if not C: print(i,'sans cible'); continue
        for y,ds in ([(last,-4)] if last is not None else [])+[((-16,9,0),-4),((-16,9,0),-9),((-16,9,-5),-1),((-22,9,3),-5),((-10,9,3),-6),((-16,6,5),-9)]:
            try: c,inf=raffine(o,c1(o,y,ds),C,s0,s1)
            except Exception as e: continue
            if best is None or inf[0]>best[1][0]: best=(c,inf,'9')
            if best[1][0]>45: break
        d=np.degrees((best[0]-cam0(o))[3:]).round(1); g=best[1][0]>=20 and best[1][1]<5; print(i,round(o['s']),best[1],'+' if g else '-',d,flush=True)
        if g: P[o['id']]=best; last=tuple(d); pickle.dump(P,open(FP,'wb'))
    pickle.dump(P,open(FP,'wb'))
