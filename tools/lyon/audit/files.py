# vraies files : position de chaque ligne peinte, lue sur l'image redressée de la chaussée (tous les 10 m)
from lignes import *
import pickle
VO=json.loads(re.search(r'const VOIES = (\[\[.*?\]\]);',open('/home/claude/periph-rush/js/lyon-track.js').read())[1])
FA=json.loads(re.search(r'const FACES = (\[\[.*?\]\]);',open('/home/claude/periph-rush/js/lyon-track.js').read())[1])
def nvoies(s):
    n=2
    for a,l in VO:
        if s>=a:n=l
    return n
def nface(s):
    if s<150:return 2
    for a,b,n in FA:
        if a<=s<=b:return n
    return 0
G=np.arange(-30,28.01,.05)
P={}
for k in range(179):
    im,d,a,H,h,w=lignes(k); x=a+(np.arange(h)+.5)/h*H; d=d.astype('f4'); d=cv2.blur(d,(1,3))
    for q in range(10):
        s=k*100+q*10+5; c0=max(0,int((q*10-12)/100*w)); c1=min(w,int((q*10+22)/100*w)); p=d[:,c0:c1].mean(1); P[s]=np.interp(G,x,p,left=0,right=0)
S=np.array(sorted(P)); Q=np.array([P[s] for s in S]); Q=Q/(Q+.12); Q=np.array(Q)
def suit(lo,hi,pas=.05,lisse=1.1,prior=None,pp=.05):
    # chemin le plus marqué entre lo(s) et hi(s)
    n=len(S); W=int(round((hi-lo).max()/.05))+1; C=np.full((n,W),1e3); 
    for i in range(n):
        g=lo[i]+np.arange(W)*.05; o=np.interp(g,G,Q[i]); C[i]=-o+(pp*np.abs(g-prior[i]) if prior is not None else 0); C[i][g>hi[i]+1e-6]=1e3
    D=C[0].copy(); B=np.zeros((n,W),int); J=np.arange(W)
    for i in range(1,n):
        dl=(lo[i]-lo[i-1]); g=np.abs((J[:,None]*.05+dl)-J[None]*.05); T=D[None]+lisse*g; B[i]=T.argmin(1); D=T.min(1)+C[i]
    j=D.argmin(); out=np.zeros(n); q=np.zeros(n)
    for i in range(n-1,-1,-1): out[i]=lo[i]+j*.05; q[i]=np.interp(out[i],G,Q[i]); j=B[i][j]
    return out,q
from scipy.ndimage import median_filter,gaussian_filter1d
lis=lambda a:gaussian_filter1d(median_filter(a,5),1.2)
n=np.array([nvoies(s) for s in S]); L=[np.full(len(S),1.2)]; q_=[]
for k in range(1,5):
    lo=L[-1]+2.75; hi=L[-1]+3.9; o,q=suit(lo,hi,prior=L[-1]+3.3); 
    ok=k<=n; L.append(o); q_.append(np.where(ok,q,np.nan))
R=np.array(L)
if __name__=='__main__':
    for i in range(0,len(S),12): print(S[i],n[i],' '.join(f'{R[k,i]:.2f}'+('*' if k and k<=n[i] and q_[k-1][i]<.45 else '') for k in range(n[i]+1)))
pickle.dump((S,n,R,np.array(q_)),open('lignes_d.pkl','wb'))
