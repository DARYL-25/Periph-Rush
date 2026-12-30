from monde import *
M=charge()
if __name__=='__main__':
    for n,P in chemins().items():
        Q,t=dens(P,3.); O=juge(poses(Q),*M); s,l=sl(Q[:,0],Q[:,2]); v=np.abs(l)<260
        f=lambda b:' '.join(f'{int(t[a])}-{int(t[c])}(s{int(s[a])},l{int(l[a])})' for a,c in seg(b))
        def seg(b):
            i=np.flatnonzero(b); 
            if not len(i): return []
            g=np.split(i,np.flatnonzero(np.diff(i)>3)+1); return [(q[0],q[-1]) for q in g if len(q)>1]
        print(n,'L',int(t[-1]),'| HORS',f((O[:,0]>0)&v),'| HAUT',f((np.abs(O[:,1])>.3)&v),'| MUR',f((O[:,2]>0)&v))
