# petits écarts latéraux là où une trajectoire frôle un muret ou un poteau
from reste import *
M=charge(); C=pickle.load(open('chemins4.pkl','rb')); F=pickle.load(open('flux.pkl','rb'))
def tr(P,s0,d,sg=9.):
    g=np.gradient(np.c_[gf(P[:,0],2),gf(P[:,2],2)],axis=0); g/=np.hypot(*g.T)[:,None]; i=np.arange(len(P)); w=np.exp(-((i-s0)*2/sg)**2/2); Q=P.copy(); Q[:,0]+=-g[:,1]*d*w; Q[:,2]+=g[:,0]*d*w; return Q
for D,noms in((C,['b:D383','b:E6','b:X10','b:X2','Q:B','Q:DC','Q:A','Q:PA']),(F,['Q:F0','Q:F1','Q:F2','Q:G1'])):
    for n in noms:
        P,_=dens(D[n],2.); 
        for tour in range(3):
            Q,O,s,l,v=bilan(P,M,200); c=O[:,2].astype(int); i=np.flatnonzero(np.isin(c,(4,5))&v)
            if not len(i): break
            for g in np.split(i,np.flatnonzero(np.diff(i)>4)+1):
                m=int(round(g.mean())); best=None
                for d in sorted(np.arange(-1.2,1.21,.15),key=abs):
                    q=tr(P,m,d,max(9.,len(g)*2.)); a,b=max(0,m-25),min(len(P),m+26); O2=bilan(q[a:b],M,200)[1]; k=(O2[:,2]>0).sum()+.5*(O2[:,0]>0).sum()
                    if best is None or k<best[0]-.5: best=(k,d)
                if best[1]: P=tr(P,m,best[1],max(9.,len(g)*2.))
                print(n,'u',g[0]*2,g[-1]*2,'s',int(s[m]),'décalage',round(float(best[1]),2),'reste',best[0])
        D[n]=P
pickle.dump(C,open('chemins5.pkl','wb')); pickle.dump(F,open('flux5.pkl','wb'))
