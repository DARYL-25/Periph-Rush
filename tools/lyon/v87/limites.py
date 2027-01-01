# limites.py : vraies limites de conduite (voie principale et bretelles) lues dans la géométrie du jeu → limites.npz
import numpy as np,json,os,sys
from numba import njit
from profil import *
NL=380
@njit
def grave2(S,Y,H,O,s0,M):
    n_=M.shape[1]
    for n in range(len(S)):
        a,b,c=S[n,0],S[n,1],S[n,2]; k0=int(np.floor(min(a[0],b[0],c[0])-s0)); k1=int(np.floor(max(a[0],b[0],c[0])-s0))
        if k1<0 or k0>=100: continue
        o0=O[min(99,max(0,k0))]; 
        if max(a[1],b[1],c[1])<o0-15 or min(a[1],b[1],c[1])>o0+n_*.1+6: continue
        u=max(abs(a[0]-b[0])/.45,abs(a[1]-b[1])/.07,abs(Y[n,0]-Y[n,1])/.05,abs(a[0]-c[0])/.45,abs(a[1]-c[1])/.07,abs(Y[n,0]-Y[n,2])/.05,abs(b[0]-c[0])/.45,abs(b[1]-c[1])/.07,abs(Y[n,1]-Y[n,2])/.05); q=min(900,int(u)+1)
        for i in range(q+1):
            for j in range(q+1-i):
                r=i/q;t=j/q;w=1-r-t; s=r*a[0]+t*b[0]+w*c[0]; k=int(np.floor(s-s0))
                if k<0 or k>=100: continue
                g=int(np.floor((r*a[1]+t*b[1]+w*c[1]-O[k])/.1))
                if g<0 or g>=n_: continue
                h=int(np.floor((r*Y[n,0]+t*Y[n,1]+w*Y[n,2]-H[k]+1.6)/.05))
                if 0<=h<64: M[k,g]|=np.uint64(1)<<np.uint64(h)
def charge(k):
    z=np.load(f'geo/{k}.npz'); return z['t'].astype(float)
def bande(k,H,O,nl=NL):
    T=charge(k); s0=k*100.; P,D=axe(np.arange(s0-10,s0+110,.5)); q=(T[:,:,1].min(1)<H.max()+1.8)&(T[:,:,1].max(1)>H.min()-1.8); T=T[q]
    A,K=coupe(T,np.zeros(len(T),np.uint8)); T=np.array(A); S=sl(T.reshape(-1,3),P,D,s0-10).reshape(-1,3,2); ok=(np.ptp(S[:,:,0],axis=1)<9)&(np.ptp(S[:,:,1],axis=1)<9); M=np.zeros((100,nl),np.uint64); grave2(S[ok],T[ok][:,:,1],H,O,s0,M); return M
@njit
def rail(c_,i,sg):        # glissière ou muret juste derrière le bord du bas-côté ?
    n=len(c_)
    for j in range(0,9):
        q=i+int(sg)*j
        if 0<=q<n:
            for h in range(41,58):
                if (c_[q]>>np.uint64(h))&np.uint64(1): return 1.
    return 0.
@njit
def marche(c_,l0,sg,lmax):   # c_ : (nl) masques ; l0 position de départ (relative) ; renvoie distance, type 1 dur 0 doux, cote
    n=len(c_); g=0.; vide=0; l=l0
    while True:
        i=int(np.floor(l/.1))
        if i<0 or i>=n: return l,0.,g
        if abs(l-l0)>lmax: return l,0.,g
        m=c_[i]; hz=-9.; obs=False; haut=0.
        for h in range(64):
            if (m>>np.uint64(h))&np.uint64(1):
                z=-1.575+.05*h
                if z<=g+.16: hz=z
                elif z>g+.20 and z<g+1.45: obs=True
        if obs:
            for j in range(0,5):
                q=i+int(sg)*j
                if 0<=q<n:
                    for h in range(64):
                        if (c_[q]>>np.uint64(h))&np.uint64(1):
                            z=-1.575+.05*h
                            if z<g+1.45 and z-g>haut: haut=z-g
            return l,(1. if haut>=.48 else rail(c_,i,sg)),g
        if hz<-8 or hz<g-.35:
            vide+=1
            if vide>3: return l-.3*sg,rail(c_,i,sg),g
        else:
            vide=0; d=hz-g; g+=min(.12,max(-.12,d))
        if abs(g)>.30: return l,rail(c_,i,sg),g
        l+=.1*sg
if __name__=='__main__':
    L=json.load(open('lim.json')); E1=np.array([e[2] for e in L]); E1=np.max([np.roll(E1,d) for d in range(-90,91,3)],0); N=35793; Rr=np.zeros((N,3)); Gg=np.zeros((N,3)); HX=np.arange(len(HS))*5
    for k in range(358):
        s=k*100+np.arange(100); H=np.interp(s+.5,HX,HS); M=bande(k,H,np.full(100,-10.))
        for j in range(100):
            q=k*100+j
            if q>=N: break
            e=L[q]; cap=max([E1[q]+7.]+[r[2]+2. for r in e[7] if r[3]==0])
            a=marche(M[j],e[1]-.4+10,1.,cap-e[1]+.4); Rr[q]=(a[0]-10,a[1],a[2]); a=marche(M[j],e[0]+.4+10,-1.,7.); Gg[q]=(a[0]-10+.1,a[1],a[2])
    X={}
    V={}
    for q,e in enumerate(L):
        for r in e[7]:
            if r[1]>e[2]+.05: V.setdefault(r[0],{})[q]=(r[1],r[2],r[5])
    for i,v in V.items():
        qs=sorted(v); o=[]
        for k in sorted({q//100 for q in qs}):
            s=k*100+np.arange(100); c=np.array([v.get(q,v[min(qs,key=lambda x:abs(x-q))]) for q in s]); H=np.interp(s+.5,HX,HS)+c[:,2]; O=(c[:,0]+c[:,1])/2-26; M=bande(k,H,O,420)
            for j in range(100):
                q=k*100+j
                if q not in v: continue
                a=marche(M[j],26.,-1.,25.); b=marche(M[j],26.,1.,(c[j,1]-c[j,0])/2+4.); o.append((q,a[0]+O[j]+.1,a[1],b[0]+O[j],b[1],c[j,0],c[j,1]))
        X[str(i)]=np.array(o); print(i,len(o),flush=True)
    np.savez('limites.npz',R=Rr,G=Gg,**{'X'+k:v for k,v in X.items()})
