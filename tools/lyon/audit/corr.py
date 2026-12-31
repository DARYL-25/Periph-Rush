# corr.py : décale au plus juste les trajectoires (routes voisines, bretelles) qui frôlent ou traversent un obstacle, et repose leur hauteur sur la chaussée
import sys,re,json,scipy.ndimage as nd
sys.argv=['x','1','-1','-1']; src=open('juge.py').read().split("T=[];C=[]")[0].replace("D=json.load(open(f'poses{LV}.json')); R=[r for r in D['R'] if S0<=r[14]<=S1]",""); exec(src)
J='/home/claude/periph-rush/js/'; tf=open(J+'lyon-files-data.js').read(); i=tf.index('LY_CHEMINS = ')+13; e=tf.index(';\n',i); CH=json.loads(tf[i:e]); tb=open(J+'lyon-branches-data.js').read(); ib=tb.index('LY_BRANCHES = ')+14; eb=tb.index(';',ib); BR=json.loads(tb[ib:eb])
L=[]
for k,a in CH.items(): p=np.cumsum(np.array(a).reshape(-1,3),0)/100.; L.append((k,p[:,[0,1,2]]))
for b in BR: p=np.array(b['P']).reshape(-1,3); L.append(('b:'+b['nom'],p[:,[0,2,1]]))
al=np.concatenate([p for _,p in L]); T=[];C=[]
cel=set(map(tuple,np.unique((al[:,[0,2]]//6).astype(int),axis=0))); cel={(a+i,b+j) for a,b in cel for i in(-1,0,1) for j in(-1,0,1)}
kk=np.array([a*100003+b for a,b in cel]); kk.sort()
for f in sorted(glob.glob('geo/*.npz')):
    q=np.load(f); t=q['t']; c=q['c']; g=t.mean(1); m=(c!=7)&np.isin((g[:,0]//6).astype(int)*100003+(g[:,2]//6).astype(int),kk); ext=np.ptp(t[...,0],1)+np.ptp(t[...,2],1); m|=(c!=7)&(ext>12); m&=~((c==4)&(np.ptp(t[...,1],1)>4.5)); T.append(t[m]);C.append(c[m])
T=np.concatenate(T).astype('f8');C=np.concatenate(C);print(len(T)); x0,z0=T[...,0].min(),T[...,2].min(); nx=int((T[...,0].max()-x0)//CE)+1; nz=int((T[...,2].max()-z0)//CE)+1; off,idx=grille(T,x0,z0,nx,nz,CE)
DE=np.round(np.arange(-1.8,1.81,.1),2); Z0=int(np.argmin(abs(DE))); RES={}
NB={'b:'+b['nom']:b['n'] for b in BR}
for k,p in L:
    vo=(-1.75,1.75) if NB.get(k,1)==2 else (0.,)
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,[0,2]],axis=0).T))]; n=max(3,int(d[-1]/1.5)+1); u=np.linspace(0,d[-1],n); X,Y,Z=(np.interp(u,d,p[:,j]) for j in range(3)); hx=np.gradient(nd.gaussian_filter1d(X,1.5,mode='nearest'));hz=np.gradient(nd.gaussian_filter1d(Z,1.5,mode='nearest')); h=np.hypot(hx,hz); hx/=h;hz/=h
    G=np.full(n,np.nan)
    def pos(de):
        P=np.zeros((n,6)); P[:,0]=X-hz*de; P[:,2]=Z+hx*de; P[:,1]=Y; P[:,3]=np.arctan2(hx,hz); P[:,4]=2.8; P[:,5]=2.2; return P
    b=np.any([juge(pos(v),T,C,off,idx,x0,z0,nx,nz,CE)[:,2]>0 for v in vo],0)
    if not b.any(): continue
    zone=nd.binary_dilation(b,iterations=25); H=np.zeros((len(DE),n),bool)
    for a,de0 in enumerate(DE):
      for v_ in vo:
        de=de0+v_
        # hauteur du sol à cette place
        P=pos(de); m=np.nonzero(zone)[0]; Q=P[m].copy()
        for i_,q in enumerate(Q):
            c,g=sol(T,C,off,idx,x0,z0,nx,nz,CE,q[0],q[2],q[1],.6)
            if c>=0 and abs(g-q[1])<.6: q[1]=g
        O=juge(Q,T,C,off,idx,x0,z0,nx,nz,CE); H[a,m]|=(O[:,2]>0)
        H[a,m]|=(O[:,0]>=3)&(abs(de0)>.35)
    H=nd.binary_dilation(H,structure=np.ones((1,3)))
    cost=np.abs(DE)[:,None]*.25+H*6.; W=np.abs(DE[:,None]-DE[None])**2*160
    F=cost[:,0].copy()+abs(DE)*3; B=np.zeros((len(DE),n),int)
    for i_ in range(1,n): M=F[None]+W; B[:,i_]=M.argmin(1); F=M.min(1)+cost[:,i_]
    s=int((F+abs(DE)*3).argmin()); S=[s]
    for i_ in range(n-1,0,-1): s=B[s,i_]; S.append(s)
    S=np.array(S[::-1]); r=H[S,np.arange(n)]; de=nd.gaussian_filter1d(DE[S],2.5,mode='nearest'); P=pos(0.); P[:,0]=X-hz*de;P[:,2]=Z+hx*de
    y2=Y.copy(); vu=np.zeros(n,bool)
    for i_ in np.nonzero(zone)[0]:
        v=[]
        for a in(-1.2,1.2):
            for c_ in(-.7,.7):
                c,g=sol(T,C,off,idx,x0,z0,nx,nz,CE,P[i_,0]+hx[i_]*a-hz[i_]*c_,P[i_,2]+hz[i_]*a+hx[i_]*c_,Y[i_],.9)
                if c in(0,1,2,3,8) and abs(g-Y[i_])<1.2: v.append(g)
        if len(v)>=3: y2[i_]=np.median(v); vu[i_]=1
    dy=nd.gaussian_filter1d(nd.median_filter(np.where(vu,y2-Y,0),7,mode='nearest'),1.5,mode='nearest')
    P[:,1]=Y+dy; f=np.zeros(n,bool)
    for v_ in vo: P2=P.copy(); P2[:,0]-=hz*v_; P2[:,2]+=hx*v_; f|=juge(P2,T,C,off,idx,x0,z0,nx,nz,CE)[:,2]>0
    zz=lambda m:[(int(u[a[0]]),int(u[a[-1]]),int(X[a[0]]),int(Z[a[0]])) for a in np.split(np.nonzero(m)[0],np.nonzero(np.diff(np.nonzero(m)[0])>4)[0]+1) if len(a)]
    print(k,'L %.0f'%d[-1],'avant',zz(b),'| après',zz(f),'décalage max %.2f dy %.2f'%(np.abs(de).max(),np.abs(dy).max()))
    RES[k]=(d,u,de,dy,hx,hz)
import pickle; pickle.dump(RES,open('corr.pkl','wb'))
