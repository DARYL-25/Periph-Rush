from files import *
S,n,R,q=pickle.load(open('lignes_d.pkl','rb'))
Z=[(7205,7365),(7860,7975),(9820,10005),(15780,15900)]
for a,b in Z:
    e=np.argmin(np.abs(S-(b+10))); R[:,(S>=a)&(S<=b)]=R[:,e][:,None]
# au-delà de la dernière file réelle : largeur courante
for i in range(len(S)):
    for k in range(int(n[i])+1,5): R[k,i]=np.nan
D=np.zeros((5,len(S)))
for k in range(1,5):
    v=R[k].copy(); bad=np.isnan(v)
    # file absente : prolonge la dernière connue à 3,3 m de la précédente
    v[bad]=(R[k-1] if k>1 else R[0])[bad]+3.3; R[k]=v
    # lissage par morceaux de nombre de files constant
    r=np.flatnonzero(np.diff(n))+1; 
    for a,b in zip(np.r_[0,r],np.r_[r,len(S)]): 
        if b-a>4: R[k,a:b]=lis(R[k,a:b])
R[0]=np.clip(R[1]-3.3,1.2,2.4); R[0]=lis(R[0])
nf=np.array([nface(s) for s in S]); lo=np.interp(S,np.arange(len(TAB['NI']))*5,TAB['NI'])
o,q0=suit(-(lo+.5)[::1]*0+(-(lo+.6)),-(lo-.7)) if False else (None,None)
# sens opposé : lignes comptées depuis le terre-plein (positions négatives, on travaille en miroir)
Qm=Q[:,::-1]; Gm=-G[::-1]
import files
def suitM(lo,hi,prior):
    global Q,G
    a,b=files.Q,files.G; files.Q,files.G=Qm,Gm
    r=files.suit(lo,hi,prior=prior); files.Q,files.G=a,b; return r
ni=-lo; M=[]; o,q=suitM(ni-.6,ni+.7,ni); M.append(o); qq=[q]
for k in range(1,5):
    o,q=suitM(M[-1]+2.75,M[-1]+3.95,M[-1]+3.3); M.append(o); qq.append(q)
M=np.array(M); qq=np.array(qq)
for i in range(0,len(S),14):
    if nf[i]: print(S[i],nf[i],' '.join(f'-{M[k,i]:.2f}'+('*' if qq[k,i]<.45 else '') for k in range(5)),'NO',round(float(tab('NO',S[i])),1))
pickle.dump((S,n,R,nf,M,qq),open('files.pkl','wb'))
