# redresse.py : trajectoire cible des lignes sous chaque ouvrage (raccord lisse en repère monde) et décalage à appliquer
import sys; sys.path[:0]=['/home/claude/audit']
from align import *
LP=np.load('/home/claude/audit/peint.npy'); NP=LP.shape[1]
def point(s,l): P,D=axe(s); return P+np.stack([-D[:,1],D[:,0]],1)*np.asarray(l)[:,None]
def source(k,S):   # position peinte interpolée entre les tirets
    i=np.round(S*2).astype(int)%NP; L=LP[k][i].copy(); g=mq.lig(k,S%35793); ok=~np.isnan(L)
    d=np.where(ok,L-g,0)
    if ok.sum()<4: return g,ok
    x=np.nonzero(ok)[0]; d=np.interp(np.arange(len(S)),x,(L-g)[x])
    if ok.mean()>.85: return g+np.array([np.median(d[max(0,j-1):j+2]) for j in range(len(d))]),ok
    m=np.array([np.median(d[max(0,j-2):j+3]) for j in range(len(d))]); m=np.convolve(np.pad(m,3,'edge'),np.ones(7)/7,'valid'); return g+m,ok
def cible(k,a,b,d=26):
    S=np.arange(a-d,b+d+.1,.5); L,ok=source(k,S); W=point(S,L); u=np.arange(len(S))*.5
    G=(S<=a)&ok; R=(S>=b)&ok
    if G.sum()<6 or R.sum()<6: return S,L,None,ok
    f=[]
    for m,s0 in((G,a),(R,b)):
        x=S[m]-s0; c=[np.polyfit(x,W[m][:,j],2,w=np.exp(-np.abs(x)/14)) for j in(0,1)]; f.append((np.array([q[2] for q in c]),np.array([q[1] for q in c])))
    z=(S>=a)&(S<=b); t=(S[z]-a)/(b-a); H=b-a; (p0,v0),(p1,v1)=f; c=np.linalg.norm(p1-p0)/H; v0=v0/np.linalg.norm(v0)*c; v1=v1/np.linalg.norm(v1)*c
    h=((2*t**3-3*t**2+1)[:,None]*p0+(t**3-2*t**2+t)[:,None]*v0*H+(-2*t**3+3*t**2)[:,None]*p1+(t**3-t**2)[:,None]*v1*H)
    # latéral de la cible à chaque s : intersection de la courbe avec la normale
    P,D=axe(S[z]); N_=np.stack([-D[:,1],D[:,0]],1); al=[]
    for i in range(z.sum()):
        q=h-P[i]; e=q@D[i]; o=q@N_[i]; j=np.argsort(e); al.append(np.interp(0,e[j],o[j]))
    C_=L.copy(); C_[z]=al; return S,L,C_,ok
if __name__=='__main__':
    for z in sys.argv[1:]:
        a,b=map(float,z.split(',')); n=max(mq.voies(a%35793),mq.voies(b%35793)); print(z,'voies',mq.voies(a%35793),mq.voies(b%35793))
        for k in range(n+1):
            S,L,T_,ok=cible(k,a,b)
            if T_ is None: print('  ',k,'--'); continue
            i=(S>=a)&(S<=b); d=(L-T_)[i]; j=np.linspace(0,len(d)-1,11).astype(int); print('  ',k,' '.join('%5.2f'%x for x in d[j]))
