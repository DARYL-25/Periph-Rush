# écrit dans le jeu : lignes réelles, branches, voies voisines et sens opposé (trajectoires contrôlées)
import pickle,json,numpy as np
from monde import sl
J='/home/claude/periph-rush/js/'
C=pickle.load(open('chemins5.pkl','rb')); F=pickle.load(open('flux5.pkl','rb')); S,n,R,*_=pickle.load(open('files.pkl','rb'))
S2,n2,R2,M2=pickle.load(open('files_soie.pkl','rb')); k_=S<17900; S=np.r_[S[k_],S2]; n=np.r_[n[k_],n2]; R=np.concatenate([R[:,k_],R2],1)
G2=pickle.load(open('/home/claude/lyon6/axeG.pkl','rb'))[0]; HN2=np.load('/home/claude/lyon6/tables.npz')['hN']
def voieN(k):
    s=np.arange(20990.,17884,-10); l=-np.interp(s,S2,(M2[k]+M2[k+1])/2); f=lambda q,j:np.interp(q,G2[0],G2[j]); X,Z=f(s,1),f(s,2); a,b=f(s+1,1)-f(s-1,1),f(s+1,2)-f(s-1,2); h=np.hypot(a,b); return np.c_[X-b/h*l,np.interp(s,np.arange(len(HN2)),HN2)+.02,Z+a/h*l]
for k_,v in enumerate(('Q:F0','Q:F1','Q:F2')):
    N=voieN(k_); P=F[v]; j=int(np.argmin(np.hypot(P[:300,0]-N[-1,0],P[:300,2]-N[-1,2]))); print(v,'raccord',np.hypot(P[j,0]-N[-1,0],P[j,2]-N[-1,2]).round(2),(P[j,1]-N[-1,1]).round(2)); F[v]=np.r_[N,P[j+4:]]
def res(P,pas):
    d=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,2])))]; k=max(4,int(round(d[-1]/pas))+1); t=np.linspace(0,d[-1],k); return np.stack([np.interp(t,d,P[:,i]) for i in range(3)],1)
def rdp(P,tol,mx):
    K=[0]
    while K[-1]<len(P)-1:
        a=K[-1]; b=a+1
        while b+1<len(P) and b+1-a<=mx:
            c=b+1; t=np.linspace(0,1,c-a+1)[:,None]; q=P[a]+(P[c]-P[a])*t
            if np.abs(P[a:c+1]-q).max()>tol: break
            b=c
        K.append(b)
    return P[K]
T=open(J+'lyon-branches-data.js').read(); B=json.loads(T[T.index('= [')+2:T.rindex(']')+1])
for b in B:
    if 'b:'+b['nom'] not in C: continue
    P=res(C['b:'+b['nom']],4.); b['P']=[round(float(v),2)+0. for p in P for v in(p[0],p[2],p[1])]
open(J+'lyon-branches-data.js','w').write(T[:T.index('= [')+2]+json.dumps(B,ensure_ascii=False,separators=(',',':'))+';\n')
V={}
for k in('Q:A','Q:B','Q:PA','Q:DC'): V[k[2:]]=C[k]
for k in('Q:F0','Q:F1','Q:F2','Q:G0','Q:G1'): V[k[2:]]=F[k]
o={}
for k,P in V.items():
    P=rdp(res(P,2.),.05,16); q=np.round(P*100).astype(int); o[k]=[int(v) for v in np.vstack([q[:1],np.diff(q,axis=0)]).ravel()]; print(k,len(P))
i=np.argsort(S); print(S[:3],S[-1],R.shape)
L=[[int(round(v*100)) for v in R[k][i]] for k in range(5)]
open(J+'lyon-files-data.js','w').write('// généré par tools/lyon/audit/ecrit.py : lignes réellement peintes (cm depuis l’axe, tous les 10 m à partir de s = %d) et trajectoires des voies voisines (x, y, z en cm, écarts successifs)\nexport const LY_LIGNES0 = %d;\nexport const LY_LIGNES = %s;\nexport const LY_CHEMINS = %s;\n'%(S[i][0],S[i][0],json.dumps(L,separators=(',',':')),json.dumps(o,separators=(',',':'))))
