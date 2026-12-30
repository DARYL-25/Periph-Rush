# écrit dans le jeu : lignes réelles, branches, voies voisines et sens opposé (trajectoires contrôlées)
import pickle,json,numpy as np
from monde import sl
J='/home/claude/periph-rush/js/'
C=pickle.load(open('chemins5.pkl','rb')); F=pickle.load(open('flux5.pkl','rb')); S,n,R,*_=pickle.load(open('files.pkl','rb'))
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
