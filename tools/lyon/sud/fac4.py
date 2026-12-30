from fac2 import *
import warnings; warnings.filterwarnings('ignore')
SI=cv2.SIFT_create(6000,contrastThreshold=.02); CL=cv2.createCLAHE(3.,(8,8))
def gris(a): return CL.apply(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY))
RES_=.05
def cale(o,A,okA,s0,s1,y1,c,prior,it=3,vis=False,dmax=(2.5,3.5)):
    im=get(o,'hd'); W,H=im.shape[1],im.shape[0]; g=np.median(ysol(np.arange(s0,s1,RES_))); ka,da=SI.detectAndCompute(gris(A),(cv2.erode(okA.astype(np.uint8),np.ones((9,9)))*255)); info=(0,9)
    a=max(s0,o['s']-19);b=min(s1,o['s']+19); M=np.zeros(A.shape[:2],np.uint8); M[:,int((a-s0)/RES_):int((b-s0)/RES_)]=255
    for n in range(it):
        B=rect(im,c,s0,s1,y1,RES_); kb,db=SI.detectAndCompute(gris(B),M)
        if db is None or da is None: break
        m=cv2.BFMatcher().knnMatch(db,da,k=6); P=[];Q=[]
        lim=dmax if n==0 else (.8,.8)
        for q in m:  # le meilleur candidat proche, avec test de rapport parmi les proches
            z=[r for r in q if abs(kb[r.queryIdx].pt[0]-ka[r.trainIdx].pt[0])*RES_<lim[0] and abs(kb[r.queryIdx].pt[1]-ka[r.trainIdx].pt[1])*RES_<lim[1]]
            if z and (len(z)<2 or z[0].distance<.9*z[1].distance) and z[0].distance<330: P.append(kb[z[0].queryIdx].pt);Q.append(ka[z[0].trainIdx].pt)
        if len(P)<12: break
        P=np.array(P);Q=np.array(Q); Hm,ok=cv2.findHomography(P,Q,cv2.RANSAC,4.)
        if Hm is None or ok.sum()<10: break
        ok=ok.ravel()>0; P=P[ok];Q=Q[ok]
        X3,_,Z3=pts(s0+Q[:,0]*RES_,0); Y3=g-.3+(A.shape[0]-1-Q[:,1])*RES_       # position vraie
        xb,_,zb=pts(s0+P[:,0]*RES_,0); yb=g-.3+(A.shape[0]-1-P[:,1])*RES_; u,v=proj(c,xb,yb,zb,W,H)
        def f(p):
            uu,vv=proj(p,X3,Y3,Z3,W,H); du=(uu-u+W/2)%W-W/2; return np.r_[np.c_[du,vv-v].ravel()/12,(p-prior)/np.array([.7,.5,.7,.02,.015,.015])*1.5]
        r=so.least_squares(f,c,loss='soft_l1',x_scale=[1,1,1,.02,.02,.02]); c=r.x; e=np.median(np.abs(f(c)[:-6]))*12; info=(len(P),round(float(e),1))
    return c,info
if __name__=='__main__':
    out=[]
    for col,sc in(('b9db',700),('b9db',850),('d2b8',400),('d2b8',1100),('9505',600),('3e28',700)):
        s0,s1=sc-24,sc+24; A,okA=ref(s0,s1,30,RES_); c_=sorted([o for o in R if o['col'].startswith(col) and 14<o['l']<33],key=lambda o:abs(o['s']-sc))[:3]
        for o in c_:
            c0=cam0(o); c,i=cale(o,A,okA,s0,s1,30,c0,c0); X,Z,tx,tz=frame(G,np.array([o['s']])); d=c-c0; print(col,round(o['s']),i,'ds',round(d[0]*tx[0]+d[2]*tz[0],2),'dl',round(-d[0]*tz[0]+d[2]*tx[0],2),'dh',round(d[1],2),np.degrees(d[3:]).round(2),flush=True)
        out.append(np.vstack([A,rect(get(o,'hd'),c,s0,s1,30,RES_)]))
    cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(out[:3]),np.hstack(out[3:])]),[1,80])
