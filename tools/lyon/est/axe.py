# itinéraire réel : A7 (Pierre-Bénite) → pont du Rhône → boucle vers le périphérique → D383 nord
import json,math,heapq,numpy as np
R=json.load(open('/home/claude/lyon3/routes.json')); K=lambda q:(round(q[0]),round(q[1]))
SEG=[]
for f in R:
    p=f['properties']; cp=p['cpx_numero'] or ''
    if not(cp in('A7','D383','M7') or p['nature']=='Bretelle' or 'utoroute' in p['nature']): continue
    c=[tuple(q) for q in f['geometry']['coordinates']]; c=c[::-1] if p['sens_de_circulation']=='Sens inverse' else c; SEG.append((c,p))
AD={}
for i,(c,p) in enumerate(SEG): AD.setdefault(K(c[0]),[]).append(i)
def noeud(xy,fin=False): return K(min((c[-1 if fin else 0] for c,p in SEG),key=lambda q:math.dist(q[:2],xy)))
def chemin(pts):
    path=[];at=[]
    for a,b in zip(pts[:-1],pts[1:]):
        D={a:0};V={};Q=[(0,a)]
        while Q:
            d,n=heapq.heappop(Q)
            if d>D[n]: continue
            for i in AD.get(n,[]):
                c,p=SEG[i]; m=K(c[-1]); e=d+sum(math.dist(u[:2],v[:2]) for u,v in zip(c[:-1],c[1:]))
                if e<D.get(m,1e9): D[m]=e;V[m]=(n,i);heapq.heappush(Q,(e,m))
        if b not in V: b=min(V,key=lambda q:math.dist(q,b))
        L=[];n=b
        while n!=a: n,i=V[n]; L.append(i)
        for i in L[::-1]: c,p=SEG[i]; at.append((len(path)-1 if path else 0,p)); path+=c if not path else c[1:]
    P=np.array(path); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]
    return P,d,[(float(d[max(0,i)]),p['nombre_de_voies'],p['largeur_de_chaussee'],p['position_par_rapport_au_sol'],p['cpx_numero'],p['nature'][:9]) for i,p in at]
S=chemin([noeud((842742,6512900)),(843478,6512199),]);S=chemin([noeud((842742,6512900)),(843478,6512199)]); S2=chemin([(843478,6512199),(844150,6514740)]); S=(np.r_[S[0],S2[0][1:]],np.r_[S[1],S[1][-1]+S2[1][1:]],S[2]+[(q[0]+S[1][-1],*q[1:]) for q in S2[2]])
if __name__=='__main__':
    P,d,a=S; print(len(P),d[-1],P[0],P[-1])
    for q in a: print('  ',round(q[0]),q[1:])
N=S
