from bouts import *
def visi(Q,M):
    "pour chaque point : nombre d'abscisses du joueur d'où on le voit à moins de 300 m, et distance mini"
    N=[];D=[]
    for p in Q:
        k=np.flatnonzero(np.hypot(G[1]-p[0],G[2]-p[2])<300); v=[]
        for q in np.unique((G[0][k]//400).astype(int)) if len(k) else []: v+=vues(p,M,q*400+200,pas=12)
        v=set(v); N.append(len(v)); D.append(min([d for _,d in v],default=999))
    return np.array(N),np.array(D)
if __name__=='__main__':
    M=charge(); C=pickle.load(open('chemins1.pkl','rb')); KI={'b:'+b['nom']:b['k'] for b in branches()}; R={}
    for n,P in C.items():
        Q,t=dens(P,6.); N,D=visi(Q,M); R[n]=(t,N,D); i=np.flatnonzero(N>0); g=np.split(i,np.flatnonzero(np.diff(i)>2)+1) if len(i) else []
        print(n,KI.get(n),'L',int(t[-1]),'visible',' '.join(f'{int(t[a[0]])}-{int(t[a[-1]])}({D[a].min()}m)' for a in g),flush=True)
    pickle.dump(R,open('visible.pkl','wb'))
