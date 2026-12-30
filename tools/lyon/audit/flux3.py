from reste import *
from chemins import couches,gf,mf
import re,json
FA=json.loads(re.search(r'const FACES = (\[\[.*?\]\]);',open('/home/claude/periph-rush/js/lyon-track.js').read())[1])
nface=lambda s: 2 if s<150 else next((n for a,b,n in FA if a<=s<=b),0)
from scipy.spatial import cKDTree
_z=np.load('/home/claude/lyon5/tables.npz'); HN,NOt,NIt=_z['hN'],_z['NO'],_z['NI']
M=charge(); D=pickle.load(open('flux.pkl','rb')); F=pickle.load(open('flux1.pkl','rb')); H=np.zeros(24);K=np.zeros(24,int)
def haut(P):
    "cote réelle, ponts manquants et bosses enjambés"
    y=P[:,1].copy()
    for w,tol in((61,1.0),(41,.6),(25,.45)):
        r=gf(mf(y,w,mode='nearest'),8,mode='nearest'); bad=np.abs(y-r)>tol; i=np.arange(len(y))
        if bad.any(): y[bad]=np.interp(i[bad],i[~bad],y[~bad])
    return gf(y,3,mode='nearest')
for n in D:
    P,_=dens(D[n],2.); P[:,1]=haut(P)
    s,l=sl(P[:,0],P[:,2]); si=np.clip(s.astype(int),0,len(HN)-1); f=np.array([nface(a) for a in s])>0; ax=f&(s>150)&((s<7150)|(s>7760))&(l>NOt[si]-1.2)&(l<NIt[si]+1.2)&(np.abs(P[:,1]-HN[si])<2.6)
    ax=mf(ax.astype(float),15,mode='nearest')>.5; w=gf(ax.astype(float),6,mode='nearest'); w=np.clip((w-.5)*2,0,1)
    Q=dens(F[n[2:]],2.)[0]; j=cKDTree(Q[:,[0,2]]).query(P[:,[0,2]])[1]; dd=np.hypot(Q[j,0]-P[:,0],Q[j,2]-P[:,2])
    for k in(0,2): P[:,k]=gf(P[:,k]*(1-w)+Q[j,k]*w,2,mode='nearest')
    s,l=sl(P[:,0],P[:,2]); hn=np.interp(s,np.arange(len(HN)),HN); P[:,1]=gf(P[:,1]*(1-w)+(hn+.02)*w,2,mode='nearest'); P,_=dens(P,2.); D[n]=P
P=D['Q:F1']; s,l=sl(P[:,0],P[:,2]); d=[]
for i,p in enumerate(P):
    m=couches(*M,p[0],p[2],p[1]-.7,p[1]+1.2,H,K); d.append(m==0)
d=np.array(d); i=np.flatnonzero(d); TB=[]
for g in np.split(i,np.flatnonzero(np.diff(i)>4)+1): print('trou',g[0]*2,g[-1]*2,'s',int(s[g[0]]),int(s[g[-1]]),'l',int(l[g[0]]),int(l[g[-1]]),'y',P[g[0],1].round(1),P[g[-1],1].round(1),'long',len(g)*2); TB.append((g[0],g[-1]))
pickle.dump(D,open('flux.pkl','wb')); pickle.dump(TB,open('tb.pkl','wb'))
for n in D:
    r=np.gradient(D[n][:,1])/2; print(n,'pente max',round(float(np.abs(r).max()),3))
