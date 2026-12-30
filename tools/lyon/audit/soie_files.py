# files réelles et sens opposé du tronçon 17900 → 21000, ajoutés aux tables existantes
import re,json,pickle,numpy as np,cv2
import lignes as Lg
Lg.img=lambda k: cv2.resize(cv2.imread(f'/home/claude/lyon6/rt/{k}.png'),(2048,512),interpolation=cv2.INTER_CUBIC)
s=open('files.py').read().replace('range(179)','range(179,210)').replace("'lignes_d.pkl'","'lignes_soie.pkl'").replace('from lignes import *','from lignes import *\nimport re,json')
s=s.replace("if __name__=='__main__':\n    for i in range(0,len(S),12)","if 0:\n    for i in range(0,len(S),12)")
g={'__name__':'x'}; exec(compile(s,'f','exec'),g); globals().update({k:g[k] for k in('S','R','n','Q','G','suit','lis','nface','TAB','tab')})
R=R.copy()
for i in range(len(S)):
    for k in range(int(n[i])+1,5): R[k,i]=np.nan
for k in range(1,5):
    v=R[k].copy(); bad=np.isnan(v); v[bad]=(R[k-1] if k>1 else R[0])[bad]+3.3; R[k]=v; r=np.flatnonzero(np.diff(n))+1
    for a,b in zip(np.r_[0,r],np.r_[r,len(S)]):
        if b-a>4: R[k,a:b]=lis(R[k,a:b])
R[0]=lis(np.clip(R[1]-3.3,1.2,2.4))
lo=np.interp(S,np.arange(len(TAB['NI']))*5,TAB['NI']); ni=-lo; Qm=Q[:,::-1]; Gm=-G[::-1]
def suitM(a,b,prior): g['Q'],g['G']=Qm,Gm; r=g['suit'](a,b,prior=prior); g['Q'],g['G']=Q,G; return r
M=[]; o,q=suitM(ni-.6,ni+.7,ni); M.append(o)
for k in range(1,4): o,q=suitM(M[-1]+2.75,M[-1]+3.95,M[-1]+3.3); M.append(o)
M=np.array(M); M=np.array([lis(m) for m in M])
if __name__=='__main__':
    for i in range(0,len(S),10): print(S[i],n[i],R[:,i].round(2),'|',M[:,i].round(2))
    pickle.dump((S,n,R,M),open('files_soie.pkl','wb'))
