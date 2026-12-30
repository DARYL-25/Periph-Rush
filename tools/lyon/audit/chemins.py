# trajectoires finales : chaque chemin est recalé sur la vraie chaussée du jeu (latéral et hauteur) par programmation dynamique
from monde import *
from scipy.ndimage import gaussian_filter1d as gf, median_filter as mf
@njit
def couches(T,C,off,idx,x0,z0,nx,nz,CE,x,z,ylo,yhi,H,K):
    i=int((x-x0)//CE); j=int((z-z0)//CE); n=0
    if i<0 or j<0 or i>=nx or j>=nz: return 0
    for q in range(off[j*nx+i],off[j*nx+i+1]):
        t=idx[q]; c=C[t]
        if c==7: continue
        a,b,d=T[t,0],T[t,1],T[t,2]; den=(b[2]-d[2])*(a[0]-d[0])+(d[0]-b[0])*(a[2]-d[2])
        if abs(den)<1e-7: continue
        u=((b[2]-d[2])*(x-d[0])+(d[0]-b[0])*(z-d[2]))/den; v=((d[2]-a[2])*(x-d[0])+(a[0]-d[0])*(z-d[2]))/den; w=1-u-v
        if u<-1e-3 or v<-1e-3 or w<-1e-3: continue
        h=u*a[1]+v*b[1]+w*d[1]
        if h<ylo or h>yhi: continue
        nx_=(b[1]-a[1])*(d[2]-a[2])-(b[2]-a[2])*(d[1]-a[1]); nz_=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])
        if abs(den)<.85*np.sqrt(nx_*nx_+den*den+nz_*nz_): continue
        if n<24: H[n]=h; K[n]=c; n+=1
    return n
NO=41; PO=.2; NL=5
@njit
def etats(P,R,M0,M1,M2,M3,x0,z0,nx,nz,CE,bas,haut,W):
    n=len(P); Y=np.full((n,NO,NL),np.nan); K=np.full((n,NO,NL),9.); H=np.zeros(24); C=np.zeros(24,np.int64)
    for i in range(n):
        for o in range(NO):
            d=(o-NO//2)*PO; x=P[i,0]+R[i,0]*d; z=P[i,2]+R[i,1]*d; m=couches(M0,M1,M2,M3,x0,z0,nx,nz,CE,x,z,P[i,1]-bas,P[i,1]+haut,H,C)
            # fusion des couches collées (enrobé dessiné posé sur le terrain)
            k=0; od=np.argsort(-H[:m]); last=1e9
            for q in od:
                h=H[q]; c=C[q]; v={0:0.,1:0.,8:.05,2:2.2,3:2.6,4:.9,5:1.4,6:.9}[c] if False else (0. if c<=1 else .05 if c==8 else 2.2 if c==2 else 2.6 if c==3 else .9 if c==4 else .5 if c==5 else .9)
                if k>0 and .3<=last-h<1.9: continue
                if last-h<.3 and k>0:
                    if v<K[i,o,k-1]: K[i,o,k-1]=v+(.3 if last-h>.14 else 0)
                    continue
                if k>=NL: break
                Y[i,o,k]=h; K[i,o,k]=v; k+=1; last=h
    return Y,K
@njit
def obst(P,R,TG,Y,M0,M1,M2,M3,x0,z0,nx,nz,CE):
    # point (à ±.95 m du centre) proche d'un obstacle vertical, à hauteur de carrosserie
    n=len(P); O=np.zeros((n,NO,NL)); 
    for i in range(n):
        for o in range(NO):
            d=(o-NO//2)*PO; x=P[i,0]+R[i,0]*d; z=P[i,2]+R[i,1]*d
            for k in range(NL):
                y=Y[i,o,k]
                if y!=y: continue
                i0=int((x-1.6-x0)//CE); i1=int((x+1.6-x0)//CE); j0=int((z-1.6-z0)//CE); j1=int((z+1.6-z0)//CE); hit=0.
                for jj in range(max(j0,0),min(j1,nz-1)+1):
                    for ii in range(max(i0,0),min(i1,nx-1)+1):
                        for q in range(M2[jj*nx+ii],M2[jj*nx+ii+1]):
                            t=M3[q]; c=M1[t]
                            if c<4 or c==8 or hit>=6: continue
                            for hh in(.55,1.05):
                                yy=y+hh; px=np.zeros(3); pz=np.zeros(3); m=0
                                for e in range(3):
                                    A=M0[t,e];B=M0[t,(e+1)%3]
                                    if (A[1]-yy)*(B[1]-yy)<0:
                                        f=(yy-A[1])/(B[1]-A[1]); px[m]=A[0]+f*(B[0]-A[0])-x; pz[m]=A[2]+f*(B[2]-A[2])-z; m+=1
                                if m==2 and seg_rect(px[0]*TG[i,0]+pz[0]*TG[i,1],px[0]*R[i,0]+pz[0]*R[i,1],px[1]*TG[i,0]+pz[1]*TG[i,1],px[1]*R[i,0]+pz[1]*R[i,1],1.2,1.12): hit=max(hit,6. if c!=7 else 2.5)
                O[i,o,k]=hit
    return O
@njit
def dp(E,Y,pas,lo):
    n,no,nl=E.shape; D=E[0].copy(); B=np.zeros((n,no,nl),np.int64)
    for i in range(1,n):
        N=np.full((no,nl),1e9)
        for o in range(no):
            for k in range(nl):
                if Y[i,o,k]!=Y[i,o,k]: continue
                b=1e9; bj=0
                for p in range(max(0,o-2),min(no,o+3)):
                    for m in range(nl):
                        y=Y[i-1,p,m]
                        if y!=y: continue
                        dy=abs(Y[i,o,k]-y); c=D[p,m]+lo*abs(o-p)+(0 if dy<.13*pas else (dy-.13*pas)*9.)
                        if c<b: b=c; bj=p*nl+m
                if b<1e8: N[o,k]=b+E[i,o,k]; B[i,o,k]=bj
        D=N
        if D.min()>1e8: return None
    j=int(D.argmin()); out=np.zeros((n,2),np.int64)
    for i in range(n-1,-1,-1): out[i,0]=j//nl; out[i,1]=j%nl; j=B[i,j//nl,j%nl]
    return out
def recale(P,M,ancre=None,pas=2.,bas=6.,haut=3.5,rappel=.10,fixe=None):
    "P : x,y,z ; ancre 'début'/'fin' : bout qui rejoint l'axe, à ne pas déplacer ; fixe : portion (bool) latéralement imposée"
    Q,t=dens(P,pas); g=np.gradient(np.c_[gf(Q[:,0],2,mode='nearest'),gf(Q[:,2],2,mode='nearest')],axis=0); TG=g/np.hypot(*g.T)[:,None]; R=np.c_[-TG[:,1],TG[:,0]]
    Y,K=etats(Q,R,*M,bas,haut,1.); O=obst(Q,R,TG,Y,*M)
    # la largeur de la voiture doit aussi porter : moyenne des coûts à ±.8 m sur la même couche
    E=np.full(Y.shape,1e9); d=(np.arange(NO)-NO//2)*PO
    for o in range(NO):
        for k in range(NL):
            ok=~np.isnan(Y[:,o,k]); c=K[:,o,k].copy()*.5
            for w in(-4,4):
                p=o+w
                if not 0<=p<NO: c+=1.; continue
                dy=np.abs(Y[:,p,:]-Y[:,o,k][:,None]); dy=np.where(np.isnan(dy),9,dy); j=dy.argmin(1); m=dy[np.arange(len(Q)),j]; c+=np.where(m<.35,K[np.arange(len(Q)),p,j]*.25+np.clip(m-.08,0,1)*2,1.6)
            c+=O[:,o,k]+rappel*np.abs(d[o])+.02*d[o]**2+.35*np.clip(np.abs(np.nan_to_num(Y[:,o,k])-Q[:,1])-.6,0,9)
            E[ok,o,k]=c[ok]
    # trous : on garde la cote de départ
    v=np.isnan(Y).all((1,2)); 
    for i in np.flatnonzero(np.isnan(Y).all(2).any(1)):
        for o in range(NO):
            if np.isnan(Y[i,o]).all(): Y[i,o,0]=Q[i,1]; E[i,o,0]=3.+.1*abs(d[o])
    if ancre:
        a=np.arange(len(Q)) if ancre=='début' else np.arange(len(Q))[::-1]
        for i in range(len(Q)):
            r=np.clip(1-a[i]*pas/7,0,1)
            if r>0: E[i]+=(np.abs(d)*1.6*r)[:,None]
    r=dp(E,Y,pas,.35)
    if r is None: return None
    i=np.arange(len(Q)); o=d[r[:,0]]; y=Y[i,r[:,0],r[:,1]]; o=gf(mf(o,7,mode='nearest'),3,mode='nearest'); y=gf(mf(y,5,mode='nearest'),1.2,mode='nearest')
    return np.c_[Q[:,0]+R[:,0]*o,y,Q[:,2]+R[:,1]*o],E[i,r[:,0],r[:,1]]
def bilan(P,M,vis=230):
    Q,t=dens(P,2.); O=juge(poses(Q),*M); s,l=sl(Q[:,0],Q[:,2]); v=np.abs(l)<vis; return Q,O,s,l,v
if __name__=='__main__':
    M=charge(); KI={'b:'+b['nom']:b['k'] for b in branches()}; out={}
    for n,P in chemins().items():
        r=recale(P,M,ancre={'part':'début','arr':'fin'}.get(KI.get(n)))
        a=bilan(P,M)[1:]; b=bilan(r[0],M); f=lambda O,v:f'hors {int((O[v,0]>0).sum())} haut {int((np.abs(O[v,1])>.3).sum())} mur {int((O[v,2]>0).sum())}'
        print(n,len(b[0]),'AVANT',f(a[0],a[3]),'APRES',f(b[1],b[4]),flush=True); out[n]=r[0]
    pickle.dump(out,open('chemins1.pkl','wb'))
