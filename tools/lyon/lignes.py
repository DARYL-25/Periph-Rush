from ortho import *
def reponse(ax,s0,s1,l0,l1):
    out=[]
    for a in np.arange(s0,s1,100):
        b=bande(ax,a,min(a+100,s1),l0,l1,.1).astype(float); g=b.min(2); w=cv2.GaussianBlur(g,(1,3),0); up=np.roll(w,5,0);dn=np.roll(w,-5,0); r=np.clip(np.minimum(w-up,w-dn),0,40); r[(g<95)]*=.4; out.append(r)
    R=np.concatenate(out,1); return R[:, :R.shape[1]//10*10].reshape(R.shape[0],-1,10).mean(2)   # pas 1 m
def dp(R,pen=1.2,lo=None,hi=None):
    H,W=R.shape; k=np.arange(H); C=np.zeros((H,W)); B=np.zeros((H,W),int); c=-R[:,0]; 
    for j in range(W):
        if j:
            best=None
            for d in(-1,0,1):
                p=np.roll(c,d); p[0 if d==1 else -1 if d==-1 else slice(0,0)]=1e9; p=p+pen*abs(d)
                if best is None: best=p.copy(); arg=np.full(H,d)
                else: m=p<best; best[m]=p[m]; arg[m]=d
            c=best-np.minimum(R[:,j],25); B[:,j]=arg
        if lo is not None: c=np.where((k<lo[j])|(k>hi[j]),1e8,c)
    i=c.argmin(); o=np.zeros(W,int)
    for j in range(W-1,-1,-1): o[j]=i; i-=B[i,j]
    return o
def ligne(ax,s0,s1,pri,tol):
    "pri: [(s,lat)...] a priori ; tol m -> lat par metre"
    s=np.arange(s0,s1); p=np.interp(s,[q[0] for q in pri],[q[1] for q in pri]); l0=p.min()-tol-1; l1=p.max()+tol+1
    R=reponse(ax,s0,s1,l0,l1); W=R.shape[1]; s=s[:W];p=p[:W]; R=cv2.blur(R,(9,1)); o=dp(R,1.5,(p-tol-l0)/.1,(p+tol-l0)/.1); return s,l0+o*.1,R[o,np.arange(W)]
def apercu(ax,s0,s1,l0,l1,L,f,res=.12,pas=250):
    im=[]
    for a in range(s0,s1,pas):
        b=bande(ax,a,a+pas,l0,l1,res); 
        for (s,l,_),c in L:
            q=(s>=a)&(s<a+pas); cv2.polylines(b,[np.c_[(s[q]-a)/res,(l[q]-l0)/res].astype(np.int32)],False,c,1)
        for k in range(0,pas,50): cv2.putText(b,str(a+k),(int(k/res),14),0,.5,(0,255,255),1)
        im+=[b,np.full((4,b.shape[1],3),255,np.uint8)]
    cv2.imwrite(f,np.vstack(im))
if __name__=='__main__':
    import pickle
    s0,s1=2850,6150
    SL=ligne('S',s0,s1,[(2850,-3),(3300,-3.6),(3500,-5),(4600,-5),(5020,-5),(5100,-5.8),(5170,-6),(5220,-3.6),(5265,-3.0),(5290,-4.3),(5700,-5.3),(6150,-5.3)],1.6)
    pickle.dump(SL,open('/tmp/SL.pkl','wb')); apercu('S',2850,6100,-12,12,[(SL,(0,0,255))],'/tmp/b.png',.2,325)
