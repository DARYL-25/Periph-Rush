# relief unique (sans pli ni raccord) : LiDAR 2023 maillé d'un seul tenant, découpé par tronçon ; orthophoto 5 cm nettoyée (végétation, véhicules, dessous des ponts)
import sys,json,cv2,numpy as np,os,pickle
from ortho import sample,frame
from tab9 import G,RA,SOLR,x0,z0,D
from scipy.spatial import cKDTree
from scipy.ndimage import median_filter,gaussian_filter,distance_transform_edt
import fast_simplification
from ponts9 import PONTS
T=dict(np.load(D+'tables.npz')); VEG=RA['veg']; HAUT=RA['haut']; CH=[311,312,313,314,315,316,317,318,319,320,321,327,328,329,330,331,332]
A0,A1=31086,33240; Q=np.arange(A0,A1); KQ=cKDTree(np.c_[G[1][Q],G[2][Q]]); X_,Z_,TX,TZ=frame(G,Q.astype(float)); VIA=[(31754,31914),(32195,32772)]
sol_=~np.logical_or.reduce([(Q>=a)&(Q<=b) for a,b in VIA]); QS=Q[sol_]; KS=cKDTree(np.c_[G[1][QS],G[2][QS]])
def pp(SF):   # trous : remplissage lisse multi-échelle
    v=np.where(np.isfinite(SF),SF,0).astype(np.float32); w=np.isfinite(SF).astype(np.float32); P=[(v,w)]
    while min(P[-1][0].shape)>4:
        a,b=P[-1]; h,k=(a.shape[1]+1)//2,(a.shape[0]+1)//2; n=cv2.resize(a*b,(h,k),interpolation=cv2.INTER_AREA); m=cv2.resize(b,(h,k),interpolation=cv2.INTER_AREA); P.append((n/np.maximum(m,1e-6)*(m>1e-6),(m>1e-6).astype(np.float32)))
    f=P[-1][0]
    for a,b in P[-2::-1]: u=cv2.resize(f,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR); f=a*b+u*(1-b)
    return f
SF=pp(median_filter(SOLR,3)); np.save('/tmp/sf9.npy',SF)
def bil(A,x,z): return cv2.remap(A.astype(np.float32),((x-x0)*2-.5).astype(np.float32).reshape(1,-1) if x.ndim==1 else ((x-x0)*2-.5).astype(np.float32),((z-z0)*2-.5).astype(np.float32).reshape(1,-1) if x.ndim==1 else ((z-z0)*2-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(x.shape)
def ppv(x,z,sol=False):
    K,q=(KS,QS) if sol else (KQ,Q); d,i=K.query(np.c_[x.ravel(),z.ravel()],workers=2); k=q[i]-A0; l=-(x.ravel()-X_[k])*TZ[k]+(z.ravel()-Z_[k])*TX[k]; l=np.where(np.abs(l)<1e-9,1e-9,l); return q[i].reshape(x.shape),(np.sign(l)*np.maximum(np.abs(l),0)).reshape(x.shape),d.reshape(x.shape)
I0=lambda s:np.interp(s,(31316,31340,31374),(20.95,21.05,21.12))
def altitude(x,z):
    y=bil(SF,x,z); s,l,d=ppv(x,z,True); ok=d<60; hS,hN,BR,BL,NO,NI=[T[k][s] for k in('hS','hN','BR','BL','NO','NI')]; fa=(s>=31772); bl=np.minimum(BL,.3); near=np.abs(np.abs(l)-d)<.8
    own=ok&near&(l>np.where((s>=31250)&(s<=31371),bl+.25,bl-.35))&(l<BR+.25); y=np.where(own,hS-.28,y); opp=ok&near&fa&(l>NO-1.7)&(l<np.maximum(NI,-.4)+.3)&~own; y=np.where(opp,hN-.28,y); mid=ok&near&fa&(l>=NI+.3)&(l<=bl-.35); y=np.where(mid,np.clip(y,np.minimum(hS,hN)-.1,np.maximum(hS,hN)+.05),y)
    e=l-BR; k=ok&near&(e>=.25)&(e<4)&(np.abs(y-hS)<1.0); y=np.where(k,y+(hS-.05-y)*np.clip(1-e/4,0,1),y); e=bl-l; k=ok&near&~fa&(e>=.35)&(e<3)&(np.abs(y-hS)<1.); y=np.where(k,y+(hS-.05-y)*np.clip(1-e/3,0,1),y)
    # trémie sous les deux ponts de l'anneau : la route basse continue dessous
    ga=near&(s>=31357)&(s<=31379)&((l>-28)&(l<-2.2)|(l>-54)&(l<-42.8))&(bil(np.isnan(SOLR).astype(np.float32),x,z)>.4); y=np.where(ga,21.12,y)
    gb=near&(s>=31316)&(s<=31374)&(l>-23.5)&(l<-2.6)&(bil(np.isnan(SOLR).astype(np.float32),x,z)>.4); y=np.where(gb,np.minimum(y,I0(s)),y)
    # pied des murs construits : le relief reste plat jusque derrière le parement, puis remonte
    I=np.interp; m_=ok&near
    xd=I(s,(31118,31138,31148,31160,31172,31184,31226),(12.2,12.1,11.6,11.05,10.95,10.65,10.55)); y=np.where(m_&(s>=31118)&(s<=31227)&(l>BR-.2)&(l<xd),hS-.12,y)
    xg=I(s,(31526,31529,31540,31560,31580,31600,31613),(-7.5,-6.5,-5.2,-3.2,-2.45,-2.25,-2.15)); y=np.where(m_&(s>=31526)&(s<=31613)&(l<BL+.2)&(l>xg),hS-.12,y)
    y=np.where(m_&(s>=31952)&(s<=32152)&(l>BR-.2)&(l<I(s,(31952,31958,31990,32113,32152),(10.3,10.7,10.2,10.2,10.3))),hS-.12,y); y=np.where(m_&(s>=31958)&(s<=32132)&(l<NO-1.5)&(l>I(s,(31958,31990,32132),(-13.,-9.75,-9.95))),hN-.12,y)
    y=np.where(m_&(s>=31976)&(s<=32112)&((l>10.6)&(l<14)|(l<-10.2)&(l>-14)),np.maximum(y,hS+8.0),y)
    y=np.where(m_&(s>=31122)&(s<=31206)&(l<BL+.2)&(l>BL-1.4),hS-.12,y)
    y=np.where(m_&(s>=31248)&(s<=31371)&(l<=BL+.25)&(l>-3.2),np.minimum(y,hS+I(s,(31248,31256,31268,31280,31292,31316,31340,31371),(-1.3,-2.,-2.5,-3.,-3.6,-4.6,-5.,-5.5))),y)
    y=np.where(m_&(s>=33200)&(l>BR)&(l<17.6),hS-.1,y)
    return y
def maille(res=1.,part=.24):
    lo=np.array([G[1][Q].min(),G[2][Q].min()])-66; hi=np.array([G[1][Q].max(),G[2][Q].max()])+66; gx=np.arange(lo[0],hi[0],res);gz=np.arange(lo[1],hi[1],res); x,z=np.meshgrid(gx,gz); s,l,d=ppv(x,z); 
    dom=(d<63)&(s>=31090)&(s<33226)&np.isin(s//100,CH); dom&=~((s<31122)&(np.abs(l)<14.5))   # l'ouverture du tunnel est percée plus bas
    y=altitude(x,z); H,W=x.shape; ix=np.arange(H*W).reshape(H,W); c=dom[:-1,:-1]&dom[1:,:-1]&dom[1:,1:]&dom[:-1,1:]; a,b,e,f=ix[:-1,:-1][c],ix[1:,:-1][c],ix[1:,1:][c],ix[:-1,1:][c]; I=np.r_[np.c_[a,b,e],np.c_[a,e,f]]; u,inv=np.unique(I,return_inverse=True); V=np.c_[x.ravel(),y.ravel(),z.ravel()][u]; I=inv.reshape(-1,3); print('triangles',len(I),flush=True)
    V2,I2=fast_simplification.simplify(V.astype(np.float32),I.astype(np.int32),target_count=int(len(I)*part),agg=3); print('→',len(I2)); return np.asarray(V2,float),np.asarray(I2)
# ---------- texture ----------
import shapely; from shapely import contains_xy
from shapely.geometry import LineString
def ruban(P,a,b): L=LineString(P[:,[0,2]]); return L.buffer((b-a)/2,cap_style=2)
def poly(s0,s1,f0,f1): q=np.arange(s0,s1+1,2.); X,Z,tx,tz=frame(G,q); a,b=f0(q),f1(q); return shapely.Polygon(np.r_[np.c_[X-tz*a,Z+tx*a],np.c_[X-tz*b,Z+tx*b][::-1]]).buffer(0)
t=lambda k:(lambda q:np.interp(q,np.arange(len(T[k])),T[k]))
DECKS=[ruban(PONTS['A'][0][11:-12],-5.8,6.2),ruban(PONTS['B'][0][12:-12],-6.2,6.2),poly(31756,31912,lambda q:t('NO')(q)-2.2,lambda q:t('BR')(q)+1.2),poly(31991,32111,lambda q:t('NO')(q)-2.,lambda q:t('BR')(q)+1.)]
RT=[]
for f in json.load(open(D+'routes.json')):
    p=f['properties']; c=np.array(f['geometry']['coordinates'])
    if p['nature'] in('Sentier','Chemin','Escalier','Route empierrée') or not(838500<c[0][0]<841200 and 6519400<c[0][1]<6521200): continue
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
    V,I=maille(); s,l,d=ppv(V[I].mean(1)[:,0],V[I].mean(1)[:,2]); N=normales(V,I); N*=np.sign(N[:,1:2]+1e-9); f=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); m=f[:,1]<0; I[m]=I[m][:,::-1]; np.savez(D+'terre9.npz',V=V,I=I,N=N,s=s)
    for c in [int(q) for q in sys.argv[1:]] or CH:
        J=I[s//100==c]; 
        if not len(J): continue
        u,inv=np.unique(J,return_inverse=True); P=V[u]; J=inv.reshape(-1,3); th=np.arctan2(TZ,TX)[c*100-A0 if c*100>=A0 else 0:][:100]; a=np.arctan2(np.sin(th).mean(),np.cos(th).mean()); best=None
        for da in np.radians(np.arange(-45,46,3)): 
            e=a+da; U=P[:,0]*np.cos(e)+P[:,2]*np.sin(e); W_=-P[:,0]*np.sin(e)+P[:,2]*np.cos(e); ar=np.ptp(U)*np.ptp(W_)
            if best is None or ar<best[0]*.985: best=(ar,e,U.min(),np.ptp(U),W_.min(),np.ptp(W_))
        _,e,u0,du,w0,dw=best; W=2048; H=int(np.clip(round(W*dw/du/4)*4,1024,2048)); uu=u0+(np.arange(W)+.5)/W*du; ww=w0+(np.arange(H)+.5)/H*dw; x=uu[None]*np.cos(e)-ww[:,None]*np.sin(e); z=uu[None]*np.sin(e)+ww[:,None]*np.cos(e)
        im=nettoie(sample(x,z,1),x,z,c,du/W); uv=np.c_[(P[:,0]*np.cos(e)+P[:,2]*np.sin(e)-u0)/du,(-P[:,0]*np.sin(e)+P[:,2]*np.cos(e)-w0)/dw]
        ecrire(O+f's{c}.bin',P,N[u],uv,J.astype(np.uint32)); cv2.imwrite(O+f's{c}.png',im); print(c,len(J),W,H,'cm/px',round(du/W*100,1),flush=True)
