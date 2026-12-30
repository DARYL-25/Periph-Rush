from prolonge import *
from chemins import recale,gf
from scipy.spatial import cKDTree
M=charge(); C=pickle.load(open('chemins4.pkl','rb')); S,n_,R_,nf,ML,_=pickle.load(open('files.pkl','rb')); HN=np.load('/home/claude/lyon5/tables.npz')['hN']
W=644
def mo(s,l,h,L):
    X,Z,tx,tz=[float(v[0]) for v in frame(G,np.array([float(s)]))]; c=pt(s,l)[0]; k=2*h/W; L=np.array(L,float); a=(L[:,0]-W/2)*k; b=(W/2-L[:,1])*k; return np.c_[c[0]-tz*a+tx*b,np.full(len(L),np.nan),c[1]+tx*a+tz*b]
from scipy.interpolate import PchipInterpolator as PI
def fin(P,pas=2.): d=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,2])))]; t=np.arange(0,d[-1]+.01,pas); return np.c_[PI(d,P[:,0])(t),np.interp(t,d,P[:,1]),PI(d,P[:,2])(t)]
def decal(P,o): g=np.gradient(np.c_[gf(P[:,0],3,mode='nearest'),gf(P[:,2],3,mode='nearest')],axis=0); g/=np.hypot(*g.T)[:,None]; return np.c_[P[:,0]-g[:,1]*o,P[:,1],P[:,2]+g[:,0]*o]
def file(k,a,b):
    "centre de la file k du sens opposé, de l'abscisse a vers b (a>b)"
    s=np.arange(a,b,-5.); lo=np.interp(s,S,gf(ML[k],1.5)); hi=np.interp(s,S,gf(ML[k+1],1.5)); q=pt(s,-(lo+hi)/2); return np.c_[q[:,0],HN[np.clip(s.astype(int),0,len(HN)-1)],q[:,1]]
Y=lambda P,ref: P if not np.isnan(P[:,1]).any() else np.c_[P[:,0],ref(P),P[:,2]]
def zref(P):
    "cote BD TOPO la plus proche"
    A=np.concatenate([dens(c,3.)[0] for c,s,i in RS if np.hypot(c[:,0]-P[len(P)//2,0],c[:,2]-P[len(P)//2,2]).min()<900]); return A[cKDTree(A[:,[0,2]]).query(P[:,[0,2]])[1],1]
KA={}
def route(p,d,arr,L,choix=0):
    V=suites(p,d,arr,L); return V
if __name__=='__main__':
    # tronçons hors axe, relevés sur la vue de dessus (sens de circulation) ; milieu de chaussée
    g1=mo(14560,-30,110,[(412,2),(372,192),(345,300),(292,392),(212,512),(132,642)])
    p=file(1,14620,14600)[-1]; q=file(1,13895,13880)[0]
    a=mo(13950,-30,110,[(140,12),(215,130),(290,270),(340,400),(375,560),(392,640)])
    d=(g1[-1]-g1[-2])[[0,2]]; d/=np.hypot(*d); V=suites(g1[-1]*[1,0,1],d,False,900)
    for v in V: 
        e=np.hypot(v[:,0]-a[0,0],v[:,2]-a[0,2]); print('A',round(e.min(),1),e.argmin())
    v=min(V,key=lambda v:np.hypot(v[:,0]-a[0,0],v[:,2]-a[0,2]).min()); i=np.hypot(v[:,0]-a[0,0],v[:,2]-a[0,2]).argmin(); KA['A']=np.r_[g1,v[25:i-20:25],a]
    # virage 10102 -> 9870
    b=np.r_[mo(10050,10,110,[(372,-20),(340,60),(300,160),(250,250),(200,310),(150,365),(125,420),(120,480),(140,540),(190,585),(250,612),(330,625),(400,632)])]
    KA['B']=b
    c=mo(9880,-20,110,[(190,-40),(235,60),(280,140),(318,215),(345,310),(362,400)]); KA['C']=c
    pickle.dump(KA,open('ka.pkl','wb')); D={'Q:gA':KA['A'],'Q:gB':KA['B'],'Q:gC':KA['C']}
    for k in D: D[k]=fin(np.c_[D[k][:,0],np.nan_to_num(zref(D[k])),D[k][:,2]])
    for k in(0,1,2): 
        for i,(x,y) in enumerate(((17890,14600),(13890,10110),(9868,7895),(7250,2))): D[f'Q:f{k}{i}']=file(k,x,y)
    pickle.dump(D,open('flux0.pkl','wb'))
