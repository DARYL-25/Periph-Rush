from monde import *
def vues(P,M,s0,h=1.35,pas=10):
    "abscisses du joueur d'où le point P est visible à moins de 300 m, devant"
    o=[]
    for s in np.arange(max(5,s0-420),min(17755,s0+420),pas):
        X,Z,tx,tz=[float(q[0]) for q in frame(G,np.array([s]))]; e=np.array([X-tz*6,HS[int(s)]+h,Z+tx*6]); d=P-e; L=np.hypot(d[0],d[2]); av=d[0]*tx+d[2]*tz
        if L>300 or av<L*.45 or L<3: continue
        if not rayon(*M,e[0],e[1],e[2],P[0],P[1]+.9,P[2]): o.append((int(s),int(L)))
    return o
if __name__=='__main__':
    M=charge()
    for n,P in chemins().items():
        for nom,p in(('début',P[0]),('fin',P[-1])):
            if n[0]=='b' and (nom=='début')==(dict((b['nom'],b['k']) for b in branches())[n[2:]]=='part'): continue
            s,l=sl(np.array([p[0]]),np.array([p[2]])); 
            # l'axe peut repasser : on teste toutes les abscisses proches
            k=np.flatnonzero(np.hypot(G[1]-p[0],G[2]-p[2])<300) if len(G)>2 else []
            v=[]; 
            for q in np.unique((G[0][k]//400).astype(int)) if len(k) else []: v+=vues(p,M,q*400+200,pas=10)
            v=sorted(set(v)); print(n,nom,'s',int(s[0]),'l',int(l[0]),'vu de',len(v),'min',min([d for _,d in v],default=None),v[:3],v[-2:])
