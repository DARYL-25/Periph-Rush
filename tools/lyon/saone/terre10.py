# relief unique du dernier tronçon (sortie de Fourvière → Saône → Perrache → départ) : LiDAR 2023, tabliers voisins, orthophoto 5 cm nettoyée
import sys,json,cv2,numpy as np,os,pickle
from ortho import sample,frame
from scipy.spatial import cKDTree
from tab10 import RA,SOLR,x0,z0,D
from tabliers10 import G,T,viaduc
from scipy.ndimage import median_filter,gaussian_filter,distance_transform_edt
import fast_simplification
VEG=RA['veg']; HAUT=RA['haut']; CH=[350,351,352,353,354,355,356,357]
A0,A1=35030,35793+66; Q=np.arange(A0,A1); KQ=cKDTree(np.c_[G[1][Q],G[2][Q]]); X_,Z_,TX,TZ=frame(G,Q.astype(float)); QS,KS=Q,KQ
def pp(SF):   # trous : remplissage lisse multi-échelle
    v=np.where(np.isfinite(SF),SF,0).astype(np.float32); w=np.isfinite(SF).astype(np.float32); P=[(v,w)]
    while min(P[-1][0].shape)>4:
        a,b=P[-1]; h,k=(a.shape[1]+1)//2,(a.shape[0]+1)//2; n=cv2.resize(a*b,(h,k),interpolation=cv2.INTER_AREA); m=cv2.resize(b,(h,k),interpolation=cv2.INTER_AREA); P.append((n/np.maximum(m,1e-6)*(m>1e-6),(m>1e-6).astype(np.float32)))
    f=P[-1][0]
    for a,b in P[-2::-1]: u=cv2.resize(f,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR); f=a*b+u*(1-b)
    return f
def _hors(A):   # sous et sur le centre d'échanges : pas de relief (les terrasses plantées viennent du photomaillage)
    q=np.arange(35536.,35787.,.4); l=np.arange(-43.6,25.4,.4); S,Lm=np.meshgrid(q,l); X,Z,tx,tz=frame(G,S.ravel()); i=((Z+tx*Lm.ravel()-z0)*2).astype(int); j=((X-tz*Lm.ravel()-x0)*2).astype(int); A=A.copy(); A[i,j]=np.nan; return A
SOLR=_hors(SOLR); SOLR[viaduc(SOLR)]=np.nan; SF=pp(median_filter(SOLR,3)); np.save('/tmp/sf10.npy',SF)
def bil(A,x,z): return cv2.remap(A.astype(np.float32),((x-x0)*2-.5).astype(np.float32).reshape(1,-1) if x.ndim==1 else ((x-x0)*2-.5).astype(np.float32),((z-z0)*2-.5).astype(np.float32).reshape(1,-1) if x.ndim==1 else ((z-z0)*2-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(x.shape)
def ppv(x,z,sol=False):
    K,q=(KS,QS) if sol else (KQ,Q); d,i=K.query(np.c_[x.ravel(),z.ravel()],workers=2); k=q[i]-A0; l=-(x.ravel()-X_[k])*TZ[k]+(z.ravel()-Z_[k])*TX[k]; l=np.where(np.abs(l)<1e-9,1e-9,l); return q[i].reshape(x.shape),(np.sign(l)*np.maximum(np.abs(l),0)).reshape(x.shape),d.reshape(x.shape)
def altitude(x,z):
    y=bil(SF,x,z); s,l,d=ppv(x,z); ok=d<60; hS,hN,BR,BL,NO,NI=[T[k][s] for k in('hS','hN','BR','BL','NO','NI')]; near=np.abs(np.abs(l)-d)<1.2; bl=np.minimum(BL,.3); k=ok&near&(s>=35063); vide=bil(np.isnan(SOLR).astype(np.float32),x,z)>.45
    haut=(s>=35154)&(s<=35458)                       # tablier du pont et de ses rampes : le sol passe dessous
    own=k&(l>bl-.35)&(l<BR+.25); y=np.where(own,np.where(haut,np.minimum(y,hS-1.3),hS-.28),y); opp=k&(l>NO-1.7)&(l<np.maximum(NI,-.4)+.3)&~own; y=np.where(opp,np.where(haut,np.minimum(y,hN-1.3),hN-.28),y); mid=k&(l>=NI+.3)&(l<=bl-.35); y=np.where(mid&~((s>35063)&(s<35160)),np.where(haut,np.minimum(y,np.minimum(hS,hN)-1.3),np.clip(y,np.minimum(hS,hN)-.1,np.maximum(hS,hN)+.05)),y)
    e=l-BR; m=k&~haut&(e>=.25)&(e<4)&(np.abs(y-hS)<1.); y=np.where(m,y+(hS-.05-y)*np.clip(1-e/4,0,1),y)
    y=np.where(HE(x,z)>.5,np.minimum(y,-5.),y); return y
EAU=((np.nan_to_num(RA['haut'],nan=-60)<-2.2)&np.isnan(SOLR)); EAU=cv2.morphologyEx(EAU.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); _s=None
def HE(x,z):
    s,l,d=ppv(x,z); return (bil(EAU2,x,z)>.5)&(s>35178)&(s<35335)

def eau2():
    # la Saône : nappe LiDAR, prolongée sous le pont Kitchener et le nôtre entre les deux rives
    H,W=SOLR.shape; o=EAU.astype(np.float32); q=np.arange(35170,35340.); l=np.arange(-66,66.); S,Lm=np.meshgrid(q,l); X,Z,tx,tz=frame(G,S.ravel()); x=X-tz*Lm.ravel(); z=Z+tx*Lm.ravel(); v=np.isnan(SOLR)[np.clip(((z-z0)*2).astype(int),0,H-1),np.clip(((x-x0)*2).astype(int),0,W-1)].reshape(S.shape)
    a=np.interp(l,(-66,-20,-7,16,66),(35205,35203,35202,35196,35180)); b=np.interp(l,(-66,-16,13,66),(35320,35316,35302,35290)); k=(S>a[:,None])&(S<b[:,None]); i=((z-z0)*2).astype(int).reshape(S.shape); j=((x-x0)*2).astype(int).reshape(S.shape); m=k&v
    for di in(0,1):
        for dj in(0,1): o[np.clip(i+di,0,H-1)[m],np.clip(j+dj,0,W-1)[m]]=1
    return o
EAU2=eau2()
def maille(res=1.,part=.24):
    lo=np.array([G[1][Q].min(),G[2][Q].min()])-75; hi=np.array([G[1][Q].max(),G[2][Q].max()])+75; gx=np.arange(lo[0],hi[0],res);gz=np.arange(lo[1],hi[1],res); x,z=np.meshgrid(gx,gz); s,l,d=ppv(x,z); 
    dom=(d<72)&(s>=35034)&(s<35793+48)&~((s>=35538)&(s<35786)&(l>-43)&(l<24.5)); eau=HE(x,z)>.5; loin_=cv2.erode(eau.astype(np.uint8),np.ones((7,7),np.uint8))>0; dom&=~loin_
    y=altitude(x,z); H,W=x.shape; ix=np.arange(H*W).reshape(H,W); c=dom[:-1,:-1]&dom[1:,:-1]&dom[1:,1:]&dom[:-1,1:]; a,b,e,f=ix[:-1,:-1][c],ix[1:,:-1][c],ix[1:,1:][c],ix[:-1,1:][c]; I=np.r_[np.c_[a,b,e],np.c_[a,e,f]]; u,inv=np.unique(I,return_inverse=True); V=np.c_[x.ravel(),y.ravel(),z.ravel()][u]; I=inv.reshape(-1,3); print('triangles',len(I),flush=True)
    V2,I2=fast_simplification.simplify(V.astype(np.float32),I.astype(np.int32),target_count=int(len(I)*part),agg=3); print('→',len(I2)); V2=np.asarray(V2,float); I2=np.asarray(I2)
    # tête du tunnel : on ouvre le relief devant les deux tubes (et derrière la maçonnerie construite)
    c=V2[I2].mean(1); s_,l_,_=ppv(c[:,0],c[:,2]); h_=np.ptp(V2[I2][:,:,1],axis=1); I2=I2[~((s_>=35057)&(s_<=35067)&(l_>-24)&(l_<12.6)&(h_>2.2))]
    # tabliers voisins : deuxième nappe, avec rive verticale de 1,1 m
    dk=np.load(D+'dk10.npz'); g=dk['g'].astype(np.float32); F=dk['F']; m=(bil(cv2.GaussianBlur(g,(0,0),1),x,z)>.42); y2=bil(F,x,z); c=m[:-1,:-1]&m[1:,:-1]&m[1:,1:]&m[:-1,1:]; a,b,e,f=ix[:-1,:-1][c],ix[1:,:-1][c],ix[1:,1:][c],ix[:-1,1:][c]; J=np.r_[np.c_[a,b,e],np.c_[a,e,f]]; u,inv=np.unique(J,return_inverse=True); VD=np.c_[x.ravel(),y2.ravel(),z.ravel()][u]; J=inv.reshape(-1,3); VD,J=fast_simplification.simplify(VD.astype(np.float32),J.astype(np.int32),target_count=int(len(J)*.3),agg=2); print('tabliers',len(J)); VS,JS=fast_simplification.simplify(np.asarray(VD,np.float32),np.asarray(J,np.int32),target_count=int(len(J)*.3),agg=4); json.dump(dict(V=[round(float(v),1) for p in VS for v in p],I=np.asarray(JS).ravel().tolist()),open(D+'sous10.json','w')); print('sous-faces',len(JS))
    return np.r_[V2,VD],np.r_[I2,np.asarray(J)+len(V2)]
# ---------- texture ----------
import shapely; from shapely import contains_xy
from shapely.geometry import LineString
def ruban(P,a,b): L=LineString(P[:,[0,2]]); return L.buffer((b-a)/2,cap_style=2)
def poly(s0,s1,f0,f1): q=np.arange(s0,s1+1,2.); X,Z,tx,tz=frame(G,q); a,b=f0(q),f1(q); return shapely.Polygon(np.r_[np.c_[X-tz*a,Z+tx*a],np.c_[X-tz*b,Z+tx*b][::-1]]).buffer(0)
t=lambda k:(lambda q:np.interp(q,np.arange(len(T[k])),T[k]))
DECKS=[poly(35157,35455,lambda q:t('NO')(q)-2.4,lambda q:np.minimum(t('BR')(q),13.6)+1.4)]
RT=[]
for f in json.load(open(D+'routes.json')):
    p=f['properties']; c=np.array(f['geometry']['coordinates'])
    if p['nature'] in('Sentier','Chemin','Escalier','Route empierrée') or not(841200<c[0][0]<842500 and 6517800<c[0][1]<6519000): continue
    w=max(float(p['largeur_de_chaussee'] or 5),3.5)+1.6; RT.append(LineString(np.c_[c[:,0]-841700,6516900-c[:,1]]).buffer(w/2+.6))
import shapely.ops; ROUTES=shapely.ops.unary_union(RT)
def dans(P,x,z): return contains_xy(P,x.ravel(),z.ravel()).reshape(x.shape)
def ton(im): f=np.clip(im,0,255).astype(np.float32)/255; f=f**.88; f[...,0]*=.965; return np.clip(f*255,0,255).astype(np.uint8)
def nettoie(im,x,z,c,px):
    H,W=im.shape[:2]; f=im.astype(np.float32); rg=np.random.default_rng(c); y=bil(SF,x,z)
    # routes voisines : véhicules, ombres et taches → voisinage médian le long de la chaussée
    rt=dans(ROUTES,x[::4,::4],z[::4,::4]).astype(np.uint8); g=cv2.resize(im,(rt.shape[1],rt.shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32); L=g.mean(2); asp=(rt>0)&(L>66)&(L<128)&(np.ptp(g,2)<34)
    sm=lambda A,s:cv2.GaussianBlur(A.astype(np.float32),(0,0),s); w=sm(asp,9)+1e-3; loc=np.stack([sm(g[...,k]*asp,9)/w for k in range(3)],2); dif=np.abs(g-loc).max(2); bl=((rt>0)&(dif>17)).astype(np.uint8); bl=cv2.morphologyEx(bl,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(bl)
    e=4*px; big=np.isin(lab,[k for k in range(1,n) if st[k,4]*e*e>1.6 and min(st[k,2],st[k,3])*e>1.0]); big=cv2.dilate(big.astype(np.uint8),np.ones((7,7),np.uint8))&rt; M=cv2.GaussianBlur(cv2.resize(big.astype(np.float32),(W,H)),(0,0),3)[...,None]; loc=cv2.resize(loc,(W,H)); no=cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)[...,None]*11
    okl=(cv2.resize(w,(W,H))>.04)[...,None]; f=np.where(okl,f*(1-M)+(loc+no)*M,f*(1-M)+(np.array((104,103,101.))+no)*M)
    # dessous des tabliers : enrobé ou terre, sans l'image du pont
    dk=np.zeros((H,W),np.float32)
    for P in DECKS: dk=np.maximum(dk,cv2.resize(dans(P,x[::4,::4],z[::4,::4]).astype(np.float32),(W,H)))
    if dk.max()>0:
        r2=cv2.GaussianBlur(cv2.resize(rt.astype(np.float32),(W,H)),(0,0),4)[...,None]; lo=cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype(np.float32),(0,0),25)[...,None]*260; sub=(np.array((98,98,96.))+no+lo*.5)*r2+(np.array((92,104,114.))+no*1.6+lo)*(1-r2); k=cv2.GaussianBlur(dk,(0,0),3)[...,None]; f=f*(1-k)+sub*k
    # végétation vue de dessus : herbe et sous-bois
    vg=(bil((VEG>0).astype(np.float32),x,z)>.35)&(bil(np.where(HAUT>-50,HAUT,SF),x,z)-y>1.8)&(dk<.5); fi=f; ve=(fi[...,1]>fi[...,2]+3)&(fi[...,1]>fi[...,0]+5); k=cv2.dilate((vg&(cv2.resize(rt,(W,H))==0)|(ve&vg)).astype(np.uint8),np.ones((9,9),np.uint8)); k=cv2.GaussianBlur(k.astype(np.float32),(0,0),4)[...,None]
    q=cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)*26; q2=cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype(np.float32),(0,0),9)*130; f=f*(1-k)+np.stack([54+q*.7+q2*.4,84+q+q2*.6,80+q+q2],2)*k
    # ombres portées cuites : relevées
    lum=cv2.GaussianBlur(f.mean(2),(0,0),5); g_=np.clip((66-lum)/30,0,1)[...,None]*(1-k); f=f*(1+g_*np.array((.35,.62,.78)))
    return ton(f)
if __name__=='__main__':
    from passe2 import ecrire,normales; O=D+'out/'
    V,I=maille(); s,l,d=ppv(V[I].mean(1)[:,0],V[I].mean(1)[:,2]); N=normales(V,I); N*=np.sign(N[:,1:2]+1e-9); f=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); m=f[:,1]<0; I[m]=I[m][:,::-1]; np.savez(D+'terre10.npz',V=V,I=I,N=N,s=s)
    for c in [int(q) for q in sys.argv[1:]] or CH+[358]:
        J=I[(np.minimum(s//100,357)+(s>=35793))==c]; 
        if not len(J): continue
        u,inv=np.unique(J,return_inverse=True); P=V[u]; J=inv.reshape(-1,3); th=np.arctan2(TZ,TX)[min(max(c*100-A0,0),len(TX)-70):][:100]; a=np.arctan2(np.sin(th).mean(),np.cos(th).mean()); best=None
        for da in np.radians(np.arange(-45,46,3)): 
            e=a+da; U=P[:,0]*np.cos(e)+P[:,2]*np.sin(e); W_=-P[:,0]*np.sin(e)+P[:,2]*np.cos(e); ar=np.ptp(U)*np.ptp(W_)
            if best is None or ar<best[0]*.985: best=(ar,e,U.min(),np.ptp(U),W_.min(),np.ptp(W_))
        _,e,u0,du,w0,dw=best; W=2048; H=int(np.clip(round(W*dw/du/4)*4,1024,2048)); uu=u0+(np.arange(W)+.5)/W*du; ww=w0+(np.arange(H)+.5)/H*dw; x=uu[None]*np.cos(e)-ww[:,None]*np.sin(e); z=uu[None]*np.sin(e)+ww[:,None]*np.cos(e)
        im=nettoie(sample(x,z,1),x,z,c,du/W); uv=np.c_[(P[:,0]*np.cos(e)+P[:,2]*np.sin(e)-u0)/du,(-P[:,0]*np.sin(e)+P[:,2]*np.cos(e)-w0)/dw]
        ecrire(O+f's{c}.bin',P,N[u],uv,J.astype(np.uint32)); cv2.imwrite(O+f's{c}.png',im); print(c,len(J),W,H,'cm/px',round(du/W*100,1),flush=True)
