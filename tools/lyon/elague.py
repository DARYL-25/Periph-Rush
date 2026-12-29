# retire du photomaillage proche ce que les façades planes et le quai redessiné remplacent
from quai_mesh import *; from fac6 import PAN,latp; import shutil,glob; from coins import COINS
from shapely import contains_xy
O=D_+'out/'; os.makedirs(D_+'b_orig',exist_ok=True); D2_=DOM.buffer(.2)
NE=[(1270,1372)]
for c in range(2,33):
    f=O+f'b{c}.bin'; o=D_+f'b_orig/b{c}.bin'
    if not os.path.exists(o): shutil.copy2(f,o)
    b=open(o,'rb').read(); nv,ni=np.frombuffer(b,np.uint32,2); q=np.frombuffer(b,'<f4',6,8); k=32; p=np.frombuffer(b,np.uint16,nv*4,k).reshape(-1,4)[:,:3]/65535*q[3:]+q[:3]; t0=k+nv*16; dt=np.uint16 if nv<65536 else np.uint32; ix=np.frombuffer(b,dt,ni,t0).reshape(-1,3)
    ce=p[ix].mean(1); s,l=sl(ce[:,0],ce[:,2]); cut=np.zeros(len(ix),bool); y=ce[:,1]-alt(np.clip(s,320,3299),np.clip(l,14,36.5))
    cut|=contains_xy(D2_,s,l)&(y<np.where(l>32,9,7))&(l>13)
    for a,b_,l0,l1,h0,h1 in PAN:
        m=(s>=a-.1)&(s<=b_+.1); L=l0+(l1-l0)*(s-a)/(b_-a); H=h0+(h1-h0)*(s-a)/(b_-a); cut|=m&(l<L+3.6)&(l>(13 if a>320 else L-1.6))&(y<H-.15)&((s>320)|(ce[:,1]>2.3))
    for e,sg,L,dep,w0,w1,H in COINS: cut|=(np.abs(s-e)<1.3)&(l>L-.5)&(l<L+dep)&(y<H-.1)&(sg*(s-e)>-1.0)
    cut|=(s>327.5)&(s<342.6)&(l>28)&(l<46)&(y<30); cut|=(s>340)&(s<392)&(l>13)&(l<18.5)&(y>.25)&(y<6)
    cut|=(s>422)&(s<477)&(l>31)&(l<47)&(y<11.2)
    if os.path.exists(D_+'rue.pkl'):
        import pickle; from shapely import Polygon as Pg
        for P,g,h in pickle.load(open(D_+'rue.pkl','rb')): cut|=contains_xy(Pg(P).buffer(1.6),ce[:,0],ce[:,2])&(ce[:,1]>g+.5)&(ce[:,1]<g+h+9)
    if os.path.exists(D_+'murs.pkl') and c in(23,24,25):
        from shapely import LineString as Ls
        for a9,b9,y0,y1 in pickle.load(open(D_+'murs.pkl','rb')): cut|=contains_xy(Ls([a9,b9]).buffer(1.5),ce[:,0],ce[:,2])&(ce[:,1]>y0-1)&(ce[:,1]<y1+.6)
        cut|=(s>2398)&(s<2478)&(l>12)&(l<np.interp(s,[2403,2414,2424,2441,2450,2462,2476],[21,25,33,37,34.4,33.2,33]))&(ce[:,1]>4)&(ce[:,1]<13)
    cut|=(s>1583)&(s<1662)&(l>19)&(l<62)&(y>2.2)
    # petits débris (voitures, bacs, bennes fondus dans le photomaillage) : amas isolés de moins de 5 m de haut
    if c>=2:
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc_
        gy=val(SPL,ce[:,0],ce[:,2]); h_=ce[:,1]-gy; hv=p[:,1]-val(SPL,p[:,0],p[:,2]); r_=(l>9.5)&(l<72)&(h_>.28)&~cut&~np.isnan(h_); t_=ix[r_]
        if len(t_):
            _,inv=np.unique(np.round(p/.05).astype(np.int64),axis=0,return_inverse=True); inv=inv.ravel(); t2=inv[t_]; n_=inv.max()+1; _,lb=cc_(coo_matrix((np.ones(len(t2)*2),(np.r_[t2[:,0],t2[:,1]],np.r_[t2[:,1],t2[:,2]])),shape=(n_,n_)),directed=False); hm=np.full(n_,-9.); np.maximum.at(hm,lb[inv[t_].ravel()],np.nan_to_num(hv[t_].ravel())); j_=np.where(r_)[0]; ex_=np.zeros(n_)
            for a_ in (0,2):
                lo=np.full(n_,1e9); hi=np.full(n_,-1e9); np.minimum.at(lo,lb[inv[t_].ravel()],p[t_.ravel(),a_]); np.maximum.at(hi,lb[inv[t_].ravel()],p[t_.ravel(),a_]); ex_=np.maximum(ex_,hi-lo)
            bas=np.full(n_,99.); np.minimum.at(bas,lb[inv[t_].ravel()],np.nan_to_num(hv[t_].ravel(),nan=0)); k_=lb[t2[:,0]]; cut[j_[(hm[k_]<5.0)|(ex_[k_]<2.5)|((bas[k_]>2.5)&(ex_[k_]<40))]]=True
    if c==2: cut|=(s>255.5)&(s<259)&(l>30.5)&(l<50)&(ce[:,1]>2.3); cut|=(s>264.5)&(s<296)&(l>27)&(l<54)&(ce[:,1]>2.6); cut|=(s>221)&(s<258)&(l>30.5)&(l<37)&(ce[:,1]>22)
    if c in(2,3): cut|=(s>283)&(s<337)&(l>9.6)&(l<27.8)&(ce[:,1]>.35)&(ce[:,1]<6.5); cut|=(s>334)&(s<392)&(l>9.6)&(l<18.5)&(ce[:,1]>1.0)&(ce[:,1]<7)
    cut|=(s>1752)&(s<2132)&(l>11.95)&(l<14.6)&(y<3.2)
    cut|=(s>1270)&(s<1372)&(l>20)&(l<54)
    j=ix[~cut]; open(f,'wb').write(np.array([nv,j.size],np.uint32).tobytes()+b[8:t0]+j.astype(dt).tobytes()); print(c,len(ix),int(cut.sum()),end=' | ')
