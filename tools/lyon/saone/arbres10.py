from passe1 import *
HAUT=RA['haut']; Hc=np.where(VEG>1,HAUT-SP,0); Hc=np.clip(Hc,0,40); 
sm=cv2.GaussianBlur(Hc.astype(np.float32),(0,0),2.2); mx=cv2.dilate(sm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))); pk=(sm>=mx-1e-6)&(sm>2.2); j,i=np.nonzero(pk); x=rx+i/2+.25;z=rz+j/2+.25; s,l=sl(x,z)
si=np.clip(s.astype(int),0,35792); k=(s>35050)&(s<35792)&(np.abs(l)<84)
A=json.load(open(D+'abr_arbres_alignement_abrarbre.json'))['features']; from pyproj import Transformer; tr=Transformer.from_crs(4326,2154,always_xy=True)
P=[(f['properties'],tr.transform(*sorted(f['geometry']['coordinates'][:2]))) for f in A]; print(list(P[0][0].items())[:30]); ax=np.array([p[1][0]-X0 for p in P]);az=np.array([Y0-p[1][1] for p in P]); from scipy.spatial import cKDTree; K=cKDTree(np.c_[ax,az])
def kind(e): 
    e=(e or '').lower()
    for w,n in(('cypr',6),('platan',0),('popul',4),('peupl',4),('pin',2),('cedr',2),('cèdre',2),('robin',1),('ailan',1),('gledi',1),('tili',5),('carpi',5),('celtis',0),('acer',0)): 
        if w in e: return n
    return 5
out=[]
for a in range(len(x)):
    h=float(np.percentile(Hc[max(0,j[a]-3):j[a]+4,max(0,i[a]-3):i[a]+4],92)); 
    if h<2.6: continue
    d,q=K.query([x[a],z[a]]); e=P[q][0].get('essencefrancais') or P[q][0].get('essence') if d<5 else None; kd=kind(e) if e else (0 if h>13 else 5 if h>5 else 3)
    if e and d<3.5: px,pz=ax[q],az[q]
    else: px,pz=x[a],z[a]
    # rayon : surface de couronne au-dessus de h/2
    w=Hc[max(0,j[a]-16):j[a]+17,max(0,i[a]-16):i[a]+17]>h*.45; dd=nd.distance_transform_edt(w); r=float(np.clip(dd[min(16,j[a]),min(16,i[a])]/2*1.25,1.2,8)) if w.size else 3
    y=float(sol(np.array([px]),np.array([pz]))[0]); out.append([round(float(s[a]),1),round(float(px),1),round(y,1),round(float(pz),1),round(h,1),round(r,1),kd])
# sous-bois du talus de gauche, là où le LiDAR voit une végétation basse
rg=np.random.default_rng(5)
for s_ in []:
    for l_ in np.arange(-18,-3.4,3.9):
        a=s_+rg.uniform(-1.2,1.2); b=l_+rg.uniform(-1.3,1.3); X,Z,tx,tz=frame(G,np.array([a])); px,pz=float(X[0]-tz[0]*b),float(Z[0]+tx[0]*b); h=float(Hc[int((pz-rz)*2),int((px-rx)*2)])
        if h<1.6 or b>-4.2: continue
        h=min(h,rg.uniform(2.2,4.2)); out.append([round(a,1),round(px,1),round(float(sol(np.array([px]),np.array([pz]))[0]),1),round(pz,1),round(h,1),round(h*.55,1),3])
from terre10 import ROUTES,dans
dk=np.load(D+'dk10.npz')['g']
B=T['BR'];N=T['NO']; gard=[]
def val_(g,x,z): return bool(g[int((z.ravel()[0]-rz)*2),int((x.ravel()[0]-rx)*2)])
for a in out:
    p=np.array([[a[1]]]),np.array([[a[3]]]); i=int(a[0])
    if val_(dk,*p): continue
    if 35536<a[0]<35790 and -44<(lambda X,Z,tx,tz:float(-(a[1]-X[0])*tz[0]+(a[3]-Z[0])*tx[0]))(*frame(G,np.array([float(a[0])])))<26: continue
    if dans(ROUTES,*p)[0,0]: continue
    X,Zz,tx,tz=frame(G,np.array([float(i)])); l=float(-(a[1]-X[0])*tz[0]+(a[3]-Zz[0])*tx[0])
    if N[i]-1.2-a[5]*.4<l<B[i]+.8+a[5]*.4: continue
    gard.append(a)
print('avant',len(out)); out=gard
# au plus près de la route d'abord : 900 arbres
def d(a): i=int(a[0]); X,Zz,tx,tz=frame(G,np.array([float(i)])); return abs(float(-(a[1]-X[0])*tz[0]+(a[3]-Zz[0])*tx[0]))
import collections
out=[a for a in out if 35055<a[0]<35792 and (d(a)<62 or a[4]>9)]
# bois denses : on garde les arbres du premier rang, puis les plus hauts, sans entasser les couronnes
par=collections.defaultdict(list)
for a in out: par[int(a[0])//100].append((a,d(a)))
out=[]
for c,L_ in par.items():
    L_.sort(key=lambda t:max(t[1],8)/8-t[0][4]*.22); pris=[]
    for a,e in L_:
        if len(pris)>=165: break
        if all(np.hypot(a[1]-b[1],a[3]-b[3])>.62*(min(a[5],4)+min(b[5],4))*(1 if e<25 else 1.35) for b in pris): pris.append(a)
    out+=pris
out.sort(); print(len(out),np.bincount([o[6] for o in out])); json.dump(out,open(D+'arbres_pilote.json','w'))
