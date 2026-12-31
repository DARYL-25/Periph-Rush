# itinéraire réel : A7 (Pierre-Bénite) → pont du Rhône → boucle vers le périphérique → D383 nord
import json,math,heapq,numpy as np
R=json.load(open('/home/claude/lyon9/routes.json')); K=lambda q:(round(q[0]),round(q[1]))
SEG=[]
for f in R:
    p=f['properties']; cp=p['cpx_numero'] or ''
    if not(cp in('A7','D383','M7','A42BPNL','A6BPNL','M6') or p['nature'] in('Bretelle','Rond-point') or 'utoroute' in p['nature']): continue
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
S=chemin([noeud((844866,6522733)),noeud((844484,6522650),True),noeud((841768,6523240),True),noeud((840896,6522909),True),noeud((840138,6522230),True),noeud((839686,6521702),True),noeud((839076,6520815),True),noeud((838942,6520614),True),noeud((838996,6520740),True),noeud((839325,6520488),True),noeud((839801,6520078),True),noeud((842129,6518252),True),noeud((842320,6517900),True)])
if __name__=='__main__':
    P,d,a=S; print(len(P),d[-1],P[0],P[-1])
    for q in a: print('  ',round(q[0]),q[1:])
N=S
