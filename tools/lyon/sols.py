# sols réels : relief LiDAR + orthophoto 5 cm, redressés le long de l'axe ; murs et quais
from passe1 import *; from ortho import bande
AX['G']=G
EAU=np.load(D+'eau.npy')&(nd.distance_transform_edt(np.isnan(SOL))/2>1.0)
HAUT=RA['haut']; BATR=RA['bati']
def val(A,x,z): i=np.clip(((x-rx)*2).astype(int),0,A.shape[1]-1);j=np.clip(((z-rz)*2).astype(int),0,A.shape[0]-1);return A[j,i]
SPL=cv2.GaussianBlur(cv2.medianBlur(SP.astype(np.float32),5),(0,0),1.2)
RES=.1
import shapely
QU=pickle.load(open(D+'quai_part.pkl','rb'))[1].buffer(-.05) if os.path.exists(D+'quai_part.pkl') else None
def lim(s):  # bornes latérales du sol, gauche / droite (m)
    return -70,75
def chunk_sol(c):
    s0=c*100; s=np.arange(s0,s0+100.01,2.5); s[-1]=min(s[-1],3300)
    lat=np.r_[np.arange(-70,-24,4),np.arange(-24,-12,2),np.arange(-12,12,2),np.arange(12,26,1.25),np.arange(26,40,2),np.arange(40,75.1,4)]
    X,Z,tx,tz=frame(G,np.minimum(s,3299)); x=X[:,None]-tz[:,None]*lat[None];z=Z[:,None]+tx[:,None]*lat[None]; y=val(SPL,x,z).astype(float); eau=val(EAU,x,z)
    i=np.clip(s.astype(int),0,3302); NO=T['NO'][i][:,None];SR=T['SR'][i][:,None];hS=T['hS'][i][:,None];hN=T['hN'][i][:,None]; NI=T['NI'][i][:,None]; L=lat[None]
    # sous la chaussée : légèrement en dessous ; terre-plein entre les deux chaussées
    dS=(L>0)&(L<SR+1.7); dN=(L>NO-1.6)&(L<NI+.4); mid=(L<=0)&(L>=NI+.4)
    y=np.where(dS,np.minimum(y,hS)-.25,y); y=np.where(dN,np.minimum(y,hN)-.25,y); wide=(NI<-3); w=np.clip((L-NI)/(0-NI-1e-6),0,1); y=np.where(mid,hN*(1-w)+hS*w-.02+.0*w,y)
    # raccord doux avec la rive à droite quand le niveau est voisin
    e=L-(SR+1.7); k=(e>=0)&(e<5)&(np.abs(y-hS)<1.2); y=np.where(k,y+(hS-.02-y)*np.clip(1-e/5,0,1)*(np.abs(y-hS)<1.2),y)
    y=np.where((s[:,None]>2412)&(s[:,None]<2830)&(L>18),y-.45,y)
    if QU is not None: from shapely import contains_xy as cx; y=np.where(cx(QU,np.broadcast_to(s[:,None],y.shape),np.broadcast_to(L,y.shape)),y-.45,y)
    if 1600<=s0<2130 or 2300<=s0<2600:   # bretelles redessinées : le relief reste dessous
        import quai_mesh as qm; q=(L>11)&(L<30)&(((s[:,None]>1620)&(s[:,None]<2130))|((s[:,None]>2392)&(s[:,None]<2586)))&(L<np.where(s[:,None]>2300,30,22)); y=np.where(q,np.minimum(y,qm.alt(np.broadcast_to(np.clip(s,320,3299)[:,None],y.shape),np.broadcast_to(np.clip(L,10,37.5),y.shape))-.35),y)
    if 2300<=s0<2600 and QU is not None:
        from shapely import contains_xy as cx; q=cx(QU.buffer(1.9),np.broadcast_to(s[:,None],y.shape),np.broadcast_to(L,y.shape))&(s[:,None]>2396)&(s[:,None]<2586)&(L>11); y=np.where(q,np.minimum(y,qm.alt(np.broadcast_to(np.clip(s,320,3299)[:,None],y.shape),np.broadcast_to(np.clip(L,10,37.5),y.shape))-.4),y)
    bat=val(BATR,x,z)>0
    # triangles
    ns,nl=y.shape; idx=np.arange(ns*nl).reshape(ns,nl); tri=[]
    e4=(eau[:-1,:-1].astype(int)+eau[1:,:-1]+eau[:-1,1:]+eau[1:,1:]); cs=(s[:-1]+s[1:])[:,None]/2; cl=(lat[:-1]+lat[1:])[None]/2; ii_=np.clip(cs.astype(int),0,3302); ok=(e4<2)&~((cs<340)&((cl>T['SR'][ii_]+1.2)|(cl<T['NO'][ii_]-1.2)))
    a,b,c_,d=idx[:-1,:-1][ok],idx[1:,:-1][ok],idx[1:,1:][ok],idx[:-1,1:][ok]
    I=np.r_[np.c_[a,c_,b],np.c_[a,d,c_]]
    P=np.c_[x.ravel(),y.ravel(),z.ravel()]; 
    # texture redressée
    im=bande('G',s0,s0+100,-70,75,RES); H,W=im.shape[:2]
    ss=np.minimum(np.arange(W)*RES+s0,3299);ll=np.arange(H)*RES-70; Xi,Zi,ti,tj=frame(G,ss); xx=Xi[None]-tj[None]*ll[:,None]; zz=Zi[None]+ti[None]*ll[:,None]
    vg=(val(VEG,xx,zz)>0)&(val(HAUT,xx,zz)-val(SP,xx,zz)>2.2); g=im.astype(int); vert=(g[...,1]>g[...,2]+4)&(g[...,1]>g[...,0]+8)&(g.sum(2)<330)
    m=cv2.dilate(((vg)|(vert&vg)).astype(np.uint8),np.ones((9,9),np.uint8)); r=lambda q,f,it: cv2.resize(q,None,fx=f,fy=f,interpolation=it)
    sm=cv2.inpaint(r(im,.25,cv2.INTER_AREA),(r(m,.25,cv2.INTER_NEAREST)>0).astype(np.uint8),6,cv2.INPAINT_TELEA); sm=cv2.resize(cv2.GaussianBlur(sm,(0,0),2),(W,H)); rg=np.random.default_rng(c); n=cv2.GaussianBlur(rg.normal(0,26,(H,W)).astype(np.float32),(0,0),.8)[...,None]+cv2.resize(rg.normal(0,9,(H//12+1,W//12+1)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]
    a=cv2.GaussianBlur(m.astype(np.float32),(0,0),2)[...,None]; im=np.clip(im*(1-a)+(sm*.9+n)*a,0,255).astype(np.uint8)
    im=adoucir2(im)
    uv=np.c_[np.tile(((s-s0)/100)[:,None],(1,nl)).ravel(),np.tile(((lat+70)/145)[None],(ns,1)).ravel()]
    return P,I,uv,im
def adoucir2(im): f=im.astype(np.float32)/255; f=f**.9; f[...,0]*=.965; return np.clip(f*255,0,255).astype(np.uint8)
if __name__=='__main__':
    from passe2 import ecrire,normales,OUT
    for c in [int(a) for a in sys.argv[1:]] or range(33):
        P,I,uv,im=chunk_sol(c); u=np.unique(I)
        if not len(I): print(c,"eau"); continue
        mp=np.full(len(P),-1);mp[u]=np.arange(len(u)); I2=mp[I]; N=normales(P,I); N*=np.sign(N[:,1:2]+1e-9); 
        im=cv2.resize(im,(1024,1400 if 0 else 1024),interpolation=cv2.INTER_AREA) if 0 else cv2.resize(im,(1024,1484),interpolation=cv2.INTER_AREA)
        ecrire(OUT+f's{c}.bin',P[u],N[u],uv[u],I2); cv2.imwrite(OUT+f's{c}.png',im); print(c,len(I2),im.shape,flush=True)
