# profil.py : pour chaque mètre du tour, jusqu'où la chaussée est-elle réellement libre à droite et à gauche (géométrie du jeu) ?
import numpy as np,json,re,sys
from numba import njit
s_=open('/home/claude/periph-rush/js/lyon-data.js').read()
AXE=np.array(json.loads(re.search(r'LY_AXE = (\[.*?\]);',s_,re.S)[1]),float).reshape(-1,2)
TAB=json.loads(re.sub(r'([{,])\s*(\w+):',r'\1"\2":',re.search(r'LY_TAB = (\{.*?\});',s_,re.S)[1]))
HS=np.array(TAB['hS'],float); L0=-9.; NL=300; DL=.1; LN=35793
N=len(AXE)
def axe(s):
    s=np.asarray(s,float)%LN; f=np.where(s<14,s+LN,s)/2; i=np.clip(f.astype(int),1,N-4); t=(f-i)[:,None]; a,b,c,d=(AXE[i+k] for k in(-1,0,1,2))
    P=.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3); D=.5*((c-a)+2*(2*a-5*b+4*c-d)*t+3*(3*b-a-3*c+d)*t*t); D/=np.linalg.norm(D,axis=1,keepdims=True); return P,D
@njit
def coupe(T,C):
    O=[]; K=[]
    for n in range(len(T)):
        pile=[T[n]]
        while pile:
            t=pile.pop(); m=0.;j=0
            for i in range(3):
                d=np.hypot(t[i,0]-t[(i+1)%3,0],t[i,2]-t[(i+1)%3,2])
                if d>m: m=d;j=i
            if m<4.: O.append(t); K.append(C[n]); continue
            a,b,c=t[j].copy(),t[(j+1)%3].copy(),t[(j+2)%3].copy(); q=(a+b)/2; u=np.empty((3,3)); u[0]=a;u[1]=q;u[2]=c; v=np.empty((3,3)); v[0]=q;v[1]=b;v[2]=c; pile.append(u); pile.append(v)
    return O,K
@njit
def sl(V,A,D,s0):
    o=np.empty((len(V),2)); n=len(A)
    for i in range(len(V)):
        b=1e18;j=0
        for k in range(0,n,4):
            d=(V[i,0]-A[k,0])**2+(V[i,2]-A[k,1])**2
            if d<b: b=d;j=k
        for k in range(max(0,j-4),min(n,j+5)):
            d=(V[i,0]-A[k,0])**2+(V[i,2]-A[k,1])**2
            if d<b: b=d;j=k
        x=V[i,0]-A[j,0];z=V[i,2]-A[j,1]; o[i,0]=s0+j*.5+x*D[j,0]+z*D[j,1]; o[i,1]=-x*D[j,1]+z*D[j,0]
    return o
@njit
def grave(S,Y,C,H,s0,M,Cl):   # M[s][lat] : masque des hauteurs par pas de 5 cm, de -1,6 à +1,6 m de la route
    for n in range(len(S)):
        a,b,c=S[n,0],S[n,1],S[n,2]
        if max(a[1],b[1],c[1])<-9 or min(a[1],b[1],c[1])>21 or max(a[0],b[0],c[0])<s0 or min(a[0],b[0],c[0])>s0+100: continue
        u=max(abs(a[0]-b[0])/.5,abs(a[1]-b[1])/.06,abs(Y[n,0]-Y[n,1])/.05,abs(a[0]-c[0])/.5,abs(a[1]-c[1])/.06,abs(Y[n,0]-Y[n,2])/.05,abs(b[0]-c[0])/.5,abs(b[1]-c[1])/.06,abs(Y[n,1]-Y[n,2])/.05); q=min(900,int(u)+1)
        for i in range(q+1):
            for j in range(q+1-i):
                r=i/q;t=j/q;w=1-r-t; s=r*a[0]+t*b[0]+w*c[0]; l=r*a[1]+t*b[1]+w*c[1]; k=int(np.floor(s-s0)); g=int(np.floor((l+9)/.1))
                if k<0 or k>=100 or g<0 or g>=300: continue
                h=int(np.floor((r*Y[n,0]+t*Y[n,1]+w*Y[n,2]-H[k]+1.6)/.05))
                if 0<=h<64: M[k,g]|=np.uint64(1)<<np.uint64(h)
def fait(k):
    z=np.load(f'geo/{k}.npz'); T=z['t'].astype(float); C=z['c']; s0=k*100.; P,D=axe(np.arange(s0-10,s0+110,.5)); H=np.interp((s0+np.arange(100)+.5),np.arange(len(HS))*5,HS)
    d=np.hypot(T[:,:,0].mean(1)-P[120,0],T[:,:,2].mean(1)-P[120,1]); k_=(T[:,:,1].min(1)<H.max()+1.8)&(T[:,:,1].max(1)>H.min()-1.8); T=T[k_];C=C[k_]
    O,K=coupe(T,C); T=np.array(O);K=np.array(K); S=sl(T.reshape(-1,3),P,D,s0-10).reshape(-1,3,2); M=np.zeros((100,NL),np.uint64); ok=(np.ptp(S[:,:,0],axis=1)<9)&(np.ptp(S[:,:,1],axis=1)<9); grave(S[ok],T[ok][:,:,1],K[ok],H,s0,M,K); return M
if __name__=='__main__':
    A=np.zeros((35800,NL),np.uint64); import os
    for k in range(358):
        if os.path.exists(f'geo/{k}.npz'): A[k*100:k*100+100]=fait(k)
        if k%40==0: print(k,flush=True)
    np.save('profil.npy',A)
