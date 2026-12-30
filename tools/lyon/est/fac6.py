# mosaïque des façades : photo la plus en face, objets passagers remplacés par une photo voisine
from fac5 import *
PO=pickle.load(open(D+'poses.pkl','rb')); BY={o['id']:o for o in liste()}
RF=1/40.96
_gx,_gz,_,_=frame(G,np.arange(320,1710,.5))
for i in list(PO):
    if i in BY: c=PO[i][0]; BY[i]=dict(BY[i],s=320+.5*int(np.argmin((_gx-c[0])**2+(_gz-c[2])**2)))
Q9=[o['id'] for o in liste() if o['col'][:4]=='9505']
def rond(a,b,tg,td,h=22.2,r=2.4):
    "immeubles blancs à angles arrondis : deux tours, loggias en retrait"
    o=[]; n=5; L=34.85
    e=lambda d: L+1.5*(1-np.sqrt(max(0,1-(1-d/r)**2)))   # recul dans l'arrondi
    for k in range(n): d0,d1=r*k/n,r*(k+1)/n; o.append((a+d0,a+d1,e(d0),e(d1),h,h))
    o+=[(a+r,a+tg,L,L,h,h),(a+tg,b-td,35.9,35.9,h-2.2,h-2.2),(b-td,b-r,L,L,h,h)]
    for k in range(n): d0,d1=r*(1-k/n),r*(1-(k+1)/n); o.append((b-d0,b-d1,e(d0),e(d1),h,h))
    return [tuple(round(float(v),3) for v in q) for q in o]
# panneaux : s0,s1,latéral début, fin, hauteur début, fin
PAN=[(221.7,240.4,33.3,32.45,23.2,23.2),(240.4,257.2,32.45,31.15,23.2,23.2),(266.6,294,30.4,28.2,8.6,8.6),(330.6,335.2,31.8,30.6,12.6,12.6),(335.2,342.5,30.6,29.6,12.2,12.2),(422.3,426.5,32.5,32.65,31.6,31.6),(426.5,430,33.6,34.2,5.6,5.6),(430,471,34.2,35.3,11.5,11.5),(471,476.6,34.6,34.6,5.8,5.8),(342.5,350.4,29.55,29.85,21.5,21.5),(350.4,359.1,29.85,30.3,19.6,19.6),(359.1,376,30.3,31.05,21.2,21.2),(391,422.3,31.65,32.5,32.2,32.2),(476.6,511.8,34.3,34.3,22.0,22.0),
 (538,559.9,34.35,34.35,17.75,17.75),(559.9,575.4,34.33,34.33,20.0,20.0),(575.4,591.3,34.33,34.33,20.5,20.5),(591.3,605.9,34.38,34.38,17.6,17.6),(605.9,648.6,34.42,34.42,20.5,20.5),
 (662.6,682.8,34.55,34.6,16.1,16.1),(682.8,691.1,34.7,34.7,18.3,18.3),(691.1,700.4,34.7,34.75,15.5,15.5),(700.4,715.6,34.75,34.8,15.8,15.8),(715.6,735.7,34.8,34.9,16.0,16.0),(735.7,746,34.85,34.85,22.8,22.8),(746,754.6,36.1,36.1,22.6,22.6),(754.6,777.4,33.75,33.75,22.4,22.4),(777.4,782,35,35,21.8,21.8),
 (794,805.3,34.7,34.7,10.2,10.2),(806.8,824.8,34.7,34.7,16.0,16.0),(824.8,865.2,34.7,34.75,22.5,22.5),(866,875,36.1,36.1,20.5,20.5),(875,904,34.72,34.72,23.3,23.3),
 *rond(929.1,946.8,4.2,3.5),*rond(962.7,985.2,4.6,5.2),*rond(998.5,1017.2,3.9,4.5),*rond(1027.7,1051.0,5.1,7.0),(1277.6,1317.2,34.45,34.45,30.5,30.5),(1324.2,1363.7,34.45,34.45,30.5,30.5),
 (1073,1112.6,34.55,34.6,27.2,27.2),(1121,1169.6,34.55,34.6,30.4,30.4),(1374.2,1424.6,34.5,34.5,29.2,29.2),
 (1584,1592.6,34.5,34.5,9.2,9.2),(1592.6,1596.5,34.42,34.42,12.9,12.9),(1596.5,1599,34.42,34.42,14.3,16.0),(1599,1601.5,34.42,34.42,16.0,16.8),(1601.5,1605,34.42,34.42,16.9,16.9),(1605,1607.4,34.42,34.42,16.8,16.0),(1607.4,1610,34.42,34.42,16.0,14.3),(1610,1614.3,34.42,34.42,12.9,12.9),(1614.3,1620.7,34.42,34.42,9.2,9.2),(1620.7,1627.2,34.42,34.42,14.2,14.2),(1627.2,1640.7,34.45,34.45,18.4,18.4)]
def latp(s):
    l=np.full(len(s),34.6)
    for p in PAN: m=(s>=p[0])&(s<p[1]); l[m]=p[2]+(p[3]-p[2])*(s[m]-p[0])/(p[1]-p[0])
    return l
def rectP(im,c,s,h,l,g):
    X,Z,tx,tz=frame(G,s); x=X-tz*l;z=Z+tx*l; H=len(h); u,v=proj(c,np.tile(x,(H,1)),np.tile((g+h)[:,None],(1,len(s))),np.tile(z,(H,1)),im.shape[1],im.shape[0]); return cv2.remap(im,u.astype(np.float32),v.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
def mosaique(s0,s1,y1,res=RF,y0=-.25,cols=None,kmax=9,lat=None,vis=False,ids=None,dmin=3.6,occ=2.6):
    s=np.arange(s0+res/2,s1,res);h=np.arange(y0,y1,res)[::-1]+res/2; l=latp(s) if lat is None else lat(s); g=float(np.median(ysol(np.linspace(s0,s1,40)))); sc=(s0+s1)/2
    C=sorted([(abs(BY[i]['s']-sc),i) for i in PO if i in BY and abs(BY[i]['s']-sc)<(s1-s0)/2+12 and (cols is None or BY[i]['col'][:4] in cols) and (ids is None or i in ids)])
    # espacer les photos retenues, qualité d'abord
    K=[]; 
    for _,i in sorted(C,key=lambda q:(PO[q[1]][1][1]+(3 if BY[q[1]]['col'][:4]=='9505' else 0)-min(PO[q[1]][1][0],80)/40)):
        if all(abs(BY[i]['s']-BY[j]['s'])>dmin for j in K): K.append(i)
        if len(K)>=kmax: break
    if not K: return None
    R_=[];S_=[];q=4; H,W=len(h),len(s)
    for i in K:
        o=BY[i]; r=rectP(get(o,'hd'),PO[i][0],s,h,l,g); R_.append(r)
    sm=[cv2.GaussianBlur(cv2.resize(r,(W//q,H//q),interpolation=cv2.INTER_AREA),(0,0),2).astype(np.float32) for r in R_]
    # exposition commune (zone de recouvrement)
    ss=cv2.resize(s[None].astype(np.float64),(W//q,1))[0]; dist=[np.abs(ss-BY[i]['s']) for i in K]
    ref_=np.median(np.stack(sm),0); gn=[np.clip(np.median(ref_.reshape(-1,3),0)/np.maximum(1,np.median(a.reshape(-1,3),0)),.6,1.7) for a in sm]
    if occ==0:   # peu de photos : raccord de teinte mesuré là où elles se touchent
        od=sorted(range(len(K)),key=lambda k:BY[K[k]]['s']); gn=[np.ones(3) for _ in K]; b0=min(range(len(K)),key=lambda k:abs(BY[K[k]]['s']-sc)); p0=od.index(b0); lo=slice(int(sm[0].shape[0]*.12),None)
        for sq in (range(p0+1,len(od)),range(p0-1,-1,-1)):
            for t in sq:
                k=od[t]; j=od[t-1] if t>p0 else od[t+1]; mi=(BY[K[k]]['s']+BY[K[j]]['s'])/2; m_=np.abs(ss-mi)<5
                if m_.sum()<8: m_=np.abs(ss-np.clip(mi,ss[0],ss[-1]))<6
                gn[k]=gn[j]*np.clip(np.median(sm[j][lo][:,m_].reshape(-1,3),0)/np.maximum(1,np.median(sm[k][lo][:,m_].reshape(-1,3),0)),.5,2.2).mean()
    sm=[a*k for a,k in zip(sm,gn)]; w=np.stack([1/(1+(d/9)**2) for d in dist]); st=np.stack(sm); med=np.median(st,0) if len(K)>2 else st[0]
    co=[]
    for k in range(len(K)):
        e=np.abs(sm[k]-med).max(-1); e=cv2.GaussianBlur(cv2.dilate(np.clip(e/38-.45,0,2.5),np.ones((5,5))),(0,0),3) if len(K)>2 else np.zeros(sm[k].shape[:2]); co.append(dist[k][None]/7+occ*e+(dist[k][None]>25)*9)
    co=np.stack([cv2.GaussianBlur(c.astype(np.float32),(0,0),5) for c in co]); lab=co.argmin(0)
    W_=np.stack([cv2.GaussianBlur((lab==k).astype(np.float32),(0,0),2.2) for k in range(len(K))]); W_/=W_.sum(0)
    out=np.zeros((H,W,3),np.float32)
    for k in range(len(K)):
        if W_[k].max()<.01: continue
        out+=R_[k].astype(np.float32)*gn[k]*cv2.resize(W_[k],(W,H))[...,None]
    return np.clip(out,0,255).astype(np.uint8),[ (BY[i]['col'][:4],round(BY[i]['s']),PO[i][1]) for i in K]
if __name__=='__main__':
    L=[]
    for a in map(float,sys.argv[1].split(',')):
        r=mosaique(a,a+50,34,res=.05); print(r[1]); L.append(r[0])
    cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(L[k:k+2]) for k in range(0,len(L),2)]),[1,85])
