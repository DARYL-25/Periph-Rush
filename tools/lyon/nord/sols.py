# sols réels : relief LiDAR + orthophoto 5 cm, redressés le long de l'axe ; murs et quais
from passe1 import *; from ortho import bande
AX['G']=G
EAU=np.load(D+'eau.npy')&(nd.distance_transform_edt(np.isnan(SOL))/2>1.0)
HAUT=RA['haut']; BATR=RA['bati']
def val(A,x,z): i=np.clip(((x-rx)*2).astype(int),0,A.shape[1]-1);j=np.clip(((z-rz)*2).astype(int),0,A.shape[0]-1);return A[j,i]
SPL=cv2.GaussianBlur(cv2.medianBlur(SP.astype(np.float32),5),(0,0),1.2)
def _ouvrage(a,b,l0,l1):
    "bretelles qui passent en pont sur la rue : le relevé du sol y a un trou, on rétablit le tablier"
    from bake import G,frame
    from passe1 import sl
    X,Z,tx,tz=frame(G,np.array([(a+b)/2.])); i0=int((X[0]-rx)*2); j0=int((Z[0]-rz)*2); R=110; jj,ii=np.mgrid[j0-R:j0+R,i0-R:i0+R]; x=ii/2+rx+.25; z=jj/2+rz+.25; s,l=sl(x.ravel(),z.ravel()); m=(s>a)&(s<b)&(l>l0)&(l<l1)
    s,l=s[m],l[m]; P=lambda q:(lambda f:val(SPL,f[0]-f[3]*l,f[1]+f[2]*l))(frame(G,np.full(len(l),float(q)))); y=P(a)+(P(b)-P(a))*(s-a)/(b-a); k=(jj.ravel()[m],ii.ravel()[m]); SPL[k]=np.maximum(SPL[k],y)
_ouvrage(21243,21273,-24.5,-7.5); _ouvrage(21357,21385,9.,30.)
RES=.1; LF=24900; HM=np.load(D+'mid.npy')
import releve as RV
from ponts_def import masque_tabliers
import shapely; from shapely import contains_xy as cx
QU=pickle.load(open(D+'quai_part.pkl','rb'))[1].buffer(-.05) if os.path.exists(D+'quai_part.pkl') else None
def lim(s):  # bornes latérales du sol, gauche / droite (m)
    return -70,75
def chunk_sol(c):
    s0=c*100; s=np.arange(s0,s0+100.01,2.5); s[-1]=min(s[-1],LF)
    lat=np.r_[np.arange(-70,-24,4),np.arange(-24,-12,2),np.arange(-12,12,2),np.arange(12,26,1.25),np.arange(26,40,2),np.arange(40,75.1,4)]
    lat=np.unique(np.r_[np.arange(-70,-28,4),np.arange(-28,-12,1.),lat[lat>=-12]])
    if 1: lat=np.unique(np.r_[lat,np.arange(26,50,1.)])
    if 0: lat=np.unique(np.r_[lat,np.arange(-16,-8,.5),np.arange(-4.4,-.4,.4)])
    X,Z,tx,tz=frame(G,np.minimum(s,LF)); x=X[:,None]-tz[:,None]*lat[None];z=Z[:,None]+tx[:,None]*lat[None]; y=val(SPL,x,z).astype(float); eau=val(EAU,x,z)
    i=np.clip(s.astype(int),0,LF); NO=T['NO'][i][:,None];SR=T['SR'][i][:,None];hS=T['hS'][i][:,None];hN=T['hN'][i][:,None]; NI=T['NI'][i][:,None]; L=lat[None]
    ms=(s[:,None]>=14857)&(s[:,None]<=15740); m_=ms&(L>RV.I(RV.MG,s)[:,None]-.5)&(L<RV.I(RV.MD,s)[:,None]+.5); y=np.where(m_,HM[i][:,None]-.22,y)
    # sous la chaussée : légèrement en dessous ; terre-plein entre les deux chaussées
    ss_=np.broadcast_to(s[:,None],y.shape); face=np.zeros(y.shape,bool)
    for a_,b_,_n in RV.FACE: face|=(ss_>=a_)&(ss_<=b_)
    bl=np.full(len(s),0.)
    for P_ in(RV.BL,RV.BL2,RV.BL3): k_=(s>=P_[0][0])&(s<=P_[-1][0]); bl[k_]=RV.I(P_,s[k_])
    bl=np.minimum(bl,0.)[:,None]; BR_=T['BR'][i][:,None]
    dS=(L>bl-.3)&(L<BR_); dN=face&(L>NO-1.6)&(L<NI+.4)&~dS; pt_=np.zeros(y.shape,bool)
    for a_,b_ in(): pt_|=(ss_>=a_)&(ss_<=b_)
    mid=face&(L<=bl-.3)&(L>=NI+.4)&~pt_&((s[:,None]>15740))
    y=np.where(dS,np.minimum(y,hS)-.25,y); y=np.where(dN,np.minimum(y,hN)-.25,y); wide=(NI<-3); w=np.clip((L-NI)/(bl-NI-1e-6),0,1); y=np.where(mid,hN*(1-w)+hS*w-.02+.0*w,y)
    import murs_soie as MS, quai_mesh as qm
    wr=MS.pied(MS.WR,s)[:,None]; wl=MS.pied(MS.WL,s)[:,None]; Lb=np.broadcast_to(L,y.shape); sb0=np.broadcast_to(s[:,None],y.shape)
    y=np.where(np.isfinite(wr)&(Lb>=BR_)&(Lb<wr+2.0),np.minimum(y,qm.alt(np.clip(sb0,21001,24899),np.clip(np.minimum(Lb,np.nan_to_num(wr,nan=99)-.6),8.2,61.5))-.12),y); y=np.where(np.isfinite(wl)&(Lb<=NO+.5)&(Lb>wl-1.1),np.minimum(y,hN-.06),y)
    k=(sb0>24425)&(Lb>=BR_)&(Lb<16.6); y=np.where(k,np.minimum(y,hS-.35),y); k=(sb0>24453)&(Lb<=NO)&(Lb>-11.6); y=np.where(k,np.minimum(y,hN-.35),y); k=(sb0>23640)&(sb0<23815)&(Lb>=BR_-.5)&(Lb<11.7); y=np.where(k,np.minimum(y,hS-.35),y)   # derrière les murs d'accès au tunnel
    # raccord doux avec la rive à droite quand le niveau est voisin
    e=L-BR_; k=(e>=0)&(e<5)&(np.abs(y-hS)<1.2); y=np.where(k,y+(hS-.02-y)*np.clip(1-e/5,0,1)*(np.abs(y-hS)<1.2),y)
    if QU is not None and QU.intersects(shapely.box(s0,0,s0+100,99)):
        import quai_mesh as qm; sb,lb=np.broadcast_to(s[:,None],y.shape),np.broadcast_to(L,y.shape); q=cx(QU.buffer(2.2),sb,lb); y=np.where(q,np.minimum(y,qm.alt(np.clip(sb,21001,24899),np.clip(lb,8.2,61.5))-.32),y)
    # autre branche de la boucle : le sol reste sous la bretelle ; la maille ne se replie pas
    if 0:
        k_=np.arange(7480,7760) if c<74 else np.arange(7180,7262)
        X2,Z2,a2,b2=frame(G,k_.astype(float)); 
        from scipy.spatial import cKDTree
        d2,j2=cKDTree(np.c_[X2,Z2]).query(np.c_[x.ravel(),z.ravel()]); l2=-(x.ravel()-X2[j2])*b2[j2]+(z.ravel()-Z2[j2])*a2[j2]
        if c<74: kj=k_[j2]; bas_=np.where((kj>7405)&(kj<7562),T['NO'][kj]-3.2,-3.); lim_=np.where(l2<0,np.minimum(T['hS'][kj],np.where((kj>7405)&(kj<7562),T['hN'][kj],99)),T['hS'][kj])-.3; m2=(l2>bas_)&(l2<T['BR'][kj]+3.2)&(d2<22); yy=y.ravel(); yy[m2]=np.minimum(yy[m2],lim_[m2]); y=yy.reshape(y.shape)
    # triangles
    ns,nl=y.shape; idx=np.arange(ns*nl).reshape(ns,nl); tri=[]
    e4=(eau[:-1,:-1].astype(int)+eau[1:,:-1]+eau[:-1,1:]+eau[1:,1:]); cs=(s[:-1]+s[1:])[:,None]/2; cl=(lat[:-1]+lat[1:])[None]/2; ii_=np.clip(cs.astype(int),0,LF); sc_,_l=sl(((x[:-1,:-1]+x[1:,1:])/2).ravel(),((z[:-1,:-1]+z[1:,1:])/2).ravel()); pli=np.abs(sc_.reshape(e4.shape)-cs)<7; croix=pli; jac=((s[1:]-s[:-1])[:,None]>0)&((1-np.gradient(np.unwrap(np.arctan2(tz,tx)),s)[:-1][:,None]*cl)>.15); ok=(e4<2)&(pli|croix)&jac&~((cs<0)&((cl>T['SR'][ii_]+1.2)|(cl<T['NO'][ii_]-1.2)))
    a,b,c_,d=idx[:-1,:-1][ok],idx[1:,:-1][ok],idx[1:,1:][ok],idx[:-1,1:][ok]
    I=np.r_[np.c_[a,c_,b],np.c_[a,d,c_]]
    P=np.c_[x.ravel(),y.ravel(),z.ravel()]; 
    # texture redressée
    im=bande('G',s0,s0+100,-70,75,RES); H,W=im.shape[:2]
    ss=np.minimum(np.arange(W)*RES+s0,LF);ll=np.arange(H)*RES-70; Xi,Zi,ti,tj=frame(G,ss); xx=Xi[None]-tj[None]*ll[:,None]; zz=Zi[None]+ti[None]*ll[:,None]
    vg=(val(VEG,xx,zz)>0)&(val(HAUT,xx,zz)-val(SP,xx,zz)>2.2); g=im.astype(int); vert=(g[...,1]>g[...,2]+4)&(g[...,1]>g[...,0]+8)&(g.sum(2)<330)
    m=cv2.dilate(((vg)|(vert&vg)).astype(np.uint8),np.ones((9,9),np.uint8)); r=lambda q,f,it: cv2.resize(q,None,fx=f,fy=f,interpolation=it)
    sm=cv2.inpaint(r(im,.25,cv2.INTER_AREA),(r(m,.25,cv2.INTER_NEAREST)>0).astype(np.uint8),6,cv2.INPAINT_TELEA); sm=cv2.resize(cv2.GaussianBlur(sm,(0,0),2),(W,H)); rg=np.random.default_rng(c); n=cv2.GaussianBlur(rg.normal(0,26,(H,W)).astype(np.float32),(0,0),.8)[...,None]+cv2.resize(rg.normal(0,9,(H//12+1,W//12+1)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]
    a=cv2.GaussianBlur(m.astype(np.float32),(0,0),2)[...,None]; im=np.clip(im*(1-a)+(sm*.9+n)*a,0,255).astype(np.uint8)
    mk=masque_tabliers(xx,zz,c); im[mk]=(np.clip(np.array([92,104,112])+n[mk]*.7,0,255)).astype(np.uint8) if mk.any() else im[mk]
    if 1:   # herbe des talus et bas-côtés : teinte de prairie et brins nets (l'orthophoto rasante y est floue)
        BRt=T['BR'][ss.astype(int)][None]; NOt=(T['NO'][ss.astype(int)]-1.5)[None]; hors=(ll[:,None]>BRt+.8)|(ll[:,None]<NOt); f=im.astype(np.float32); b_,v_,r_=[cv2.GaussianBlur(f[...,k],(0,0),6) for k in range(3)]
        nat=(v_>b_+2)&(v_>r_-14)&((r_-b_)>4)&(v_<175); sp=cv2.GaussianBlur(val(SPL,xx,zz).astype(np.float32),(0,0),6); gy=np.abs(np.gradient(sp,axis=0))/RES; k=(hors&(nat|(gy>.24))&(val(BATR,xx,zz)==0)).astype(np.float32); k=cv2.GaussianBlur(cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((7,7))),(0,0),4)
        rg=np.random.default_rng(c+900); q=cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype(np.float32),(0,0),.7)*30; q2=cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype(np.float32),(0,0),9)*150; lum=cv2.GaussianBlur(f.mean(2),(0,0),5); e=np.clip(lum/105,.75,1.25)
        he=np.stack([58*e+q*.7+q2*.4,104*e+q+q2*.6,92*e+q+q2],2); im=np.clip(f*(1-k[...,None]*.72)+he*k[...,None]*.72,0,255).astype(np.uint8)
    im=adoucir2(im)
    uv=np.c_[np.tile(((s-s0)/100)[:,None],(1,nl)).ravel(),np.tile(((lat+70)/145)[None],(ns,1)).ravel()]
    return P,I,uv,im
def adoucir2(im): f=im.astype(np.float32)/255; f=f**.9; f[...,0]*=.965; return np.clip(f*255,0,255).astype(np.uint8)
if __name__=='__main__':
    from passe2 import ecrire,normales,OUT
    for c in [int(a) for a in sys.argv[1:]] or range(210,249):
        P,I,uv,im=chunk_sol(c); u=np.unique(I)
        if not len(I): print(c,"eau"); continue
        mp=np.full(len(P),-1);mp[u]=np.arange(len(u)); I2=mp[I]; N=normales(P,I); N*=np.sign(N[:,1:2]+1e-9); 
        im=cv2.resize(im,(1024,1400 if 0 else 1024),interpolation=cv2.INTER_AREA) if 0 else cv2.resize(im,(1024,1484),interpolation=cv2.INTER_AREA)
        ecrire(OUT+f's{c}.bin',P[u],N[u],uv[u],I2); cv2.imwrite(OUT+f's{c}.png',im); print(c,len(I2),im.shape,flush=True)
