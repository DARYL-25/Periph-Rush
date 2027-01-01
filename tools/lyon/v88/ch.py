import json,numpy as np,heapq,math
F=[f for f in json.load(open('rail.json')) if f['properties']['nature']=='Voie ferrée principale']
A=np.array(json.load(open('ax.json')))
ox,oz=A[:,0].min()-500,A[:,1].min()-500; PX=lambda x,y:(x*1.3016/.22+ox,y*1.3016/.22+oz)
K=lambda p:(round(p[0]),round(p[1])); AD={}; S=[]
for f in F:
    c=np.array(f['geometry']['coordinates'],float); P=np.c_[c[:,0]-841700,6516900-c[:,1],c[:,2]]; i=len(S); L=np.hypot(*np.diff(P[:,:2],axis=0).T).sum(); S.append((P,L,f['properties']))
    for a,b,d in((P[0],P[-1],1),(P[-1],P[0],-1)): AD.setdefault(K(a),[]).append((K(b),L,i,d))
def near(p): return min(AD,key=lambda q:math.dist(q,p))
def path(W):
    W=[near(PX(*w)) for w in W]; out=[]
    for a,b in zip(W[:-1],W[1:]):
        D={a:0};V={};Q=[(0,a)]
        while Q:
            d,n=heapq.heappop(Q)
            if n==b: break
            if d>D[n]: continue
            for m,L,i,s in AD[n]:
                if d+L<D.get(m,1e18): D[m]=d+L;V[m]=(n,i,s);heapq.heappush(Q,(d+L,m))
        if b not in V: print('pas de chemin',a,b,len(D)); continue
        L=[];n=b
        while n!=a: n,i,s=V[n]; L.append(S[i][0][::s])
        for P in L[::-1]: out+=list(P if not out else P[1:])
    return np.array(out)
C={'perrache':[(900,1100),(690,992),(560,925),(487,1130),(456,1315),(449,1480),(515,1665)],'plm':[(905,1180),(975,1760)],'grenoble':[(905,1180),(1200,1610)],'clair':[(1030,300),(1180,90)]}
R={}
for n,w in C.items():
    P=path(w); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; z=P[:,2].copy(); ok=z>0; z=np.interp(d,d[ok],z[ok]); P[:,2]=z; R[n]=P.round(2).tolist()
    D=np.array([np.hypot(A[:,0]-p[0],A[:,1]-p[1]).min() for p in P]); i=D.argmin(); j=np.hypot(A[:,0]-P[i,0],A[:,1]-P[i,1]).argmin(); print(n,len(P),round(d[-1]),'z',z.min(),z.max(),'nearest s',j*5,round(D[i],1),'z',z[i],'route y',A[j,2], 'virage max',max(abs((np.degrees(np.arctan2(*(P[k+1,:2]-P[k,:2])[::-1])-np.arctan2(*(P[k,:2]-P[k-1,:2])[::-1]))+180)%360-180) for k in range(1,len(P)-1)).round(1))
json.dump(R,open('chaines.json','w'))
