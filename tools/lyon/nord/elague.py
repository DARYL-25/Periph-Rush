# retire du photomaillage ce que la géométrie redessinée remplace (tronçons 33 à 66)
from passe1 import *; from sols import SPL,val; import shutil; from shapely import contains_xy; from shapely import Polygon as Pg
O=D+'out/'; os.makedirs(D+'b_orig',exist_ok=True); D_=D
import shapely; EM=shapely.union_all([Pg(np.asarray(P)).buffer(2.2) for P,g,h in pickle.load(open(D+'rue.pkl','rb'))]); QU=pickle.load(open(D+'quai_part.pkl','rb'))[1].buffer(.4); shapely.prepare(EM)
PY=[]
import ponts_def as PD; PT=shapely.union_all([PD.polyg(PD.nv(k)).buffer(1.6) for k in PD.NV]); shapely.prepare(PT)
import sys
for c in [int(a) for a in sys.argv[1:]] or range(210,249):
    f=O+f'b{c}.bin'; o=D_+f'b_orig/b{c}.bin'
    if not os.path.exists(o): shutil.copy2(f,o)
    b=open(o,'rb').read(); nv,ni=np.frombuffer(b,np.uint32,2); q=np.frombuffer(b,'<f4',6,8); k=32; p=np.frombuffer(b,np.uint16,nv*4,k).reshape(-1,4)[:,:3]/65535*q[3:]+q[:3]; t0=k+nv*16; dt=np.uint16 if nv<65536 else np.uint32; ix=np.frombuffer(b,dt,ni,t0).reshape(-1,3)
    ce=p[ix].mean(1); s,l=sl(ce[:,0],ce[:,2]); cut=contains_xy(EM,ce[:,0],ce[:,2])|contains_xy(QU,s,l)
    e_=np.stack([np.linalg.norm(p[ix[:,k]]-p[ix[:,(k+1)%3]],axis=1) for k in range(3)],1).max(1); a_=np.linalg.norm(np.cross(p[ix[:,1]]-p[ix[:,0]],p[ix[:,2]]-p[ix[:,0]]),axis=1); cut|=(e_>16)&(a_/e_<2.4); cut|=(e_>45)&(np.abs(l)<60); cut|=(np.abs(l)<21)&(l>-26)
    if 1:
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc_
        gy=val(SPL,ce[:,0],ce[:,2]); h_=ce[:,1]-gy; hv=p[:,1]-val(SPL,p[:,0],p[:,2]); r_=(l>9.5)&(l<125)&(h_>.1)&~cut&~np.isnan(h_); t_=ix[r_]
        if len(t_):
            _,inv=np.unique(np.round(p/.05).astype(np.int64),axis=0,return_inverse=True); inv=inv.ravel(); t2=inv[t_]; n_=inv.max()+1; _,lb=cc_(coo_matrix((np.ones(len(t2)*2),(np.r_[t2[:,0],t2[:,1]],np.r_[t2[:,1],t2[:,2]])),shape=(n_,n_)),directed=False); hm=np.full(n_,-9.); np.maximum.at(hm,lb[inv[t_].ravel()],np.nan_to_num(hv[t_].ravel())); j_=np.where(r_)[0]; ex_=np.zeros(n_)
            for a_ in (0,2):
                lo=np.full(n_,1e9); hi=np.full(n_,-1e9); np.minimum.at(lo,lb[inv[t_].ravel()],p[t_.ravel(),a_]); np.maximum.at(hi,lb[inv[t_].ravel()],p[t_.ravel(),a_]); ex_=np.maximum(ex_,hi-lo)
            bas=np.full(n_,99.); np.minimum.at(bas,lb[inv[t_].ravel()],np.nan_to_num(hv[t_].ravel(),nan=0)); k_=lb[t2[:,0]]; cut[j_[(hm[k_]<5.0)|(ex_[k_]<2.5)|((bas[k_]>2.5)&(ex_[k_]<40))]]=True
    cut|=(s>17938)&(s<18182)&(l>-25)&(l<24)|(l<3)&(l>-31)&(s<18480)|(l<3)&(l>-24)|(l>0)&(l<34)&(s>18440)&(s<19445)|(l>0)&(s>18935)&(s<19192)&(l<48)|(l>0)&(s>19185)&(s<19390)&(l<np.interp(s,[19185,19220,19265,19310,19355,19390],[47.4,46.6,43.6,38.6,32.6,30.5]))|contains_xy(PT,ce[:,0],ce[:,2])
    from sols import HAUT,SP,BATR
    import scipy.ndimage as nd
    if 'BD' not in globals(): BD=nd.binary_dilation(BATR>0,iterations=4)
    hh=ce[:,1]-val(SPL,ce[:,0],ce[:,2]); cut|=(l>8)&(l<110)&(hh>1.6)&~val(BD,ce[:,0],ce[:,2])&(val(HAUT,ce[:,0],ce[:,2])-val(SP,ce[:,0],ce[:,2])>1.5)   # arbres en bloc : remplacés par de vrais arbres
    cut|=(s>23968)&(s<24010)&(l>-60)&(l<30)|(s>24320)&(s<24372)&(l>-36)&(l<37)   # gares de péage redessinées
    for a__,b__ in PY: cut|=np.hypot(s-a__,l-b__)<11
    j=ix[~cut]; open(f,'wb').write(np.array([nv,j.size],np.uint32).tobytes()+b[8:t0]+j.astype(dt).tobytes()); print(c,len(ix),int(cut.sum()),end=' | ')
