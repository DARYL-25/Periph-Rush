# cuisson des façades HD : une image 2048 px par 50 m, panneaux plans à la cote réelle
from fac6 import *; import fac6, quai_mesh as QM
from passe2 import ecrire,OUT
PAN=fac6.PAN
NEUF=[p for p in PAN if p[0]>1270 and p[1]<1373]
ENS=[(1421.6,1424.6,1.5,7),(1413.5,1424.6,.2,1.3),(901.2,904,16,20),(663.6,668.8,3.0,4.0),(674.5,680.3,3.6,4.6),(740.6,746,19.6,22.6),(744,746,18,20.8),(772,777.3,18.5,20.6),(779.5,782,17,20.5),(759.2,762.8,2.4,3.6),(351.5,357.2,3.8,4.8),(538.4,543.6,3.9,4.8),(998.6,1002.3,2.9,4.1),(1013.2,1015.8,2.9,3.9),(1374.6,1384.5,27.6,29.8),(1358.8,1361.9,3.7,5.4),(1278.6,1282.4,4.0,5.6)]   # (s0,s1,y0,y1) enseignes à neutraliser
def sansmarque(im,s0,g0,y1):
    m=np.zeros(im.shape[:2],np.uint8)
    for a,b,c,d in ENS:
        if b>s0 and a<s0+50: m[max(0,int((y1-d)/RF)):int((y1-c)/RF),max(0,int((a-s0)/RF)):int((b-s0)/RF)]=1
    if not m.any(): return im
    p=cv2.resize(im,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); q=cv2.inpaint(p,cv2.dilate(cv2.resize(m,(p.shape[1],p.shape[0]),interpolation=0),np.ones((3,3),np.uint8)),4,cv2.INPAINT_TELEA); q=cv2.resize(q,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC); a=cv2.GaussianBlur(m.astype(np.float32),(0,0),2)[...,None]; return (im*(1-a)+q*a).astype(np.uint8)
def cols(p):   # collections ou photos imposées, poids du rejet des objets passagers
    a=p[0]; q=lambda *k: dict(ids=[Q9[i] for i in k if Q9[i] in PO])
    if 1277<a<1278: return dict(q(45,44),occ=0)
    if 1324<a<1325: return dict(q(46,48,47),occ=0)
    if 1060<a<1115: return dict(q(35),occ=0)
    if 1370<a<1430: return dict(q(49,51),occ=0)
    if 870<a<904: return dict(q(19,20),occ=0)
    if 530<a<612: return dict(q(2,3,4,5,6,7),occ=1.6)
    return dict(cols=['b9db','d2b8','ddd9','b37a','7820'])
GR=[(929,947),(962.6,985.3),(998.4,1017.3),(1027.6,1051.1),(1592.5,1614.4)]
def groupe(p):
    for a,b in GR:
        if p[0]>=a and p[1]<=b: return a,b
    return p[0],p[1]
from coins import COINS
CACHE={}
def panneau(p,A,ok):
    "image complète du groupe auquel appartient le panneau, couleur ramenée à la vue aérienne de jour"
    a,b=groupe(p); key=(a,b)
    if key in CACHE: return CACHE[key]
    ps=[q for q in PAN if q[0]>=a-.01 and q[1]<=b+.01]; ht=max(max(q[4],q[5]) for q in ps); a0=S0+np.floor((a-S0)/RF)*RF; m=mosaique(a0,a0+np.ceil((b-a0)/RF)*RF,ht+.2,**cols(p)); q=m[0].astype(np.float32); print(key,m[1])
    if p not in NEUF:
        h_=min(q_[4] for q_ in ps) if len(ps)<3 else (19.5 if a<1500 else 12); i0,i1=int((a-S0)/RES_),int((b-S0)/RES_); h1=A.shape[0]-int(3/RES_);h0=A.shape[0]-int((h_-.8)/RES_); a_=A[h0:h1,i0:i1].reshape(-1,3)[ok[h0:h1,i0:i1].ravel()]; qq=q[q.shape[0]-int((h_-.6)/RF):q.shape[0]-int(3/RF)]
        if len(a_)>500: ga=np.array([np.percentile(a_[:,j],60) for j in range(3)]); gq=np.array([np.percentile(qq[...,j],60) for j in range(3)]); g=np.clip(ga/gq,.7,2.4); g=g.mean()*(g/g.mean())**.75*.95; g*=min(1,236/np.percentile(qq*g,97)); q=q*g
    if a==1073: n=int(2.3/RF); w_=q.shape[1]; o_=int(.6/RF); q[:,:n]=q[:,n+o_:2*n+o_][:,::-1]; q[:,w_-n:]=q[:,w_-2*n-o_:w_-n-o_][:,::-1]
    if a==538: n=int(.95/RF); q[:,:n]=q[:,n:2*n][:,::-1]
    f=np.clip(q/255,0,1); lu=f.mean(-1,keepdims=True); f=np.clip(lu+(f-lu)*1.12,0,1); f=f*.82+.18*(f*f*(3-2*f)); im=(f*255).astype(np.uint8); G0=float(np.median(ysol(np.linspace(a0,b,40)))); CACHE[key]=(im,a0,ht+.2,G0); return CACHE[key]
def tuile(k,A,ok):
    s0=S0+50*k; s1=s0+50; ps=[p for p in PAN if p[1]>s0 and p[0]<s1]
    if not ps: return None
    ym=max(max(p[4],p[5]) for p in ps); y1=(int(np.ceil(ym*40.96/4))*4+16)/40.96-.25; HT=int(round((y1+.25)/RF)); r=np.zeros((HT,2048,3),np.uint8)
    for p in ps:
        im,a0,ht,g0=panneau(p,A,ok); a,b=max(0,int(round((p[0]-s0)/RF))-2),min(2048,int(round((p[1]-s0)/RF))+2); o=int(round((s0-a0)/RF)); xs=np.clip(np.arange(a,b)+o,0,im.shape[1]-1); h=min(HT,im.shape[0]); r[HT-h:,a:b]=im[im.shape[0]-h:][:,xs]; 
        if h<HT: r[:HT-h,a:b]=im[:1][:,xs]
    r=sansmarque(r,s0,0,y1); b=cv2.GaussianBlur(r,(0,0),1.1); r=cv2.addWeighted(r,1.45,b,-.45,0)
    g=float(np.median(ysol(np.linspace(s0,s1,40)))); V=[];U=[];N=[];I=[]; n=0
    for p in ps:
        a,b=max(p[0],s0),min(p[1],s1); S=np.unique(np.r_[np.arange(a,b,8.),b]); l=p[2]+(p[3]-p[2])*(S-p[0])/(p[1]-p[0]); top=p[4]+(p[5]-p[4])*(S-p[0])/(p[1]-p[0]); X,Z,tx,tz=frame(G,S); x=X-tz*l;z=Z+tx*l; yb=np.full(len(S),-.2); g=panneau(p,A,ok)[3]
        for y in(yb,top): V.append(np.c_[x,g+y,z]);U.append(np.c_[(S-s0)/50,(y1-y)/(y1+.25)]);N.append(np.c_[tz,0*tz,-tx])
        m=len(S); 
        for i in range(m-1): I+=[[n+i,n+i+1,n+m+i+1],[n+i,n+m+i+1,n+m+i]]
        n+=2*m
    def quad(P4,U4,N1):
        nonlocal n
        V.append(np.array(P4,float));U.append(np.array(U4,float));N.append(np.tile(N1,(4,1))); I.extend([[n,n+1,n+2],[n,n+2,n+3]]); n+=4
    def pos(s,l): X,Z,tx,tz=frame(G,np.array([s])); return X[0]-tz[0]*l,Z[0]+tx[0]*l,tx[0],tz[0]
    al=sorted(PAN); 
    for p,q in zip(al[:-1],al[1:]):
        if abs(p[1]-q[0])<.05 and abs(p[3]-q[2])>.12 and s0<=p[1]<s1:
            g=panneau(p,A,ok)[3]; x0,z0,tx,tz=pos(p[1],p[3]);x1,z1,_,_=pos(p[1],q[2]); t=max(p[5],q[4]) if p[3]<q[2] else q[4]; t=(p[5] if p[3]<q[2] else q[4]); sg=1 if p[3]<q[2] else -1; uu=(p[1]-sg*.12-s0)/50; quad([(x0,g-.2,z0),(x1,g-.2,z1),(x1,g+t,z1),(x0,g+t,z0)],[(uu,(y1+.2)/(y1+.25)),(uu+.0006,(y1+.2)/(y1+.25)),(uu+.0006,(y1-t)/(y1+.25)),(uu,(y1-t)/(y1+.25))],(tx*sg,0,tz*sg))
    for e,sg,L,dep,w0,w1,H_ in COINS:   # murs de côté des immeubles d'angle : même façade, reprise par tranches
        best=max(range(27),key=lambda q:min(w1,S0+50*q+50)-max(w0,S0+50*q)); 
        if best!=k: continue
        u0,u1=max(w0,s0),min(w1,s1); w=u1-u0; nb=max(1,int(round(dep/w))); pp=min(PAN,key=lambda p:abs((p[0]+p[1])/2-(w0+w1)/2)); g=panneau(pp,A,ok)[3]; r0,r1=(u0,u1) if sg<0 else (u1,u0)
        for q in range(nb):
            la,lb=L+dep*q/nb,L+dep*(q+1)/nb; x0,z0,tx,tz=pos(e,la);x1,z1,_,_=pos(e,lb); ra,rb=(r0,r1) if q%2==0 else (r1,r0); ua,ub=(ra-s0)/50,(rb-s0)/50; vb,vt=(y1+.2)/(y1+.25),(y1-H_)/(y1+.25); quad([(x0,g-.2,z0),(x1,g-.2,z1),(x1,g+H_,z1),(x0,g+H_,z0)],[(ua,vb),(ub,vb),(ub,vt),(ua,vt)],(tx*sg,0,tz*sg))
    V=np.concatenate(V);U=np.concatenate(U);N=np.concatenate(N);I=np.array(I,np.uint32); return V,N,U,I,r
if __name__=='__main__':
    A,ok=aerien(); ks=[int(x) for x in sys.argv[1:]] or range(27)
    for k in ks:
        t=tuile(k,A,ok)
        if t is None: continue
        c=int((S0+50*k)//100); n=f'v{c}_{k}'; ecrire(OUT+n+'.bin',t[0],t[1],t[2],t[3]); cv2.imwrite(OUT+n+'.png',t[4]); print(n,t[4].shape,flush=True)
