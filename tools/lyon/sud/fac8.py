from fac5 import *
import itertools
FP=D+'poses.pkl'; P=pickle.load(open(FP,'rb')); by={o['id']:o for o in liste()}
Q=[o for o in liste() if o['col'][:4]=='9505']; print(len(Q),len(P),flush=True)
def fen(o): a=max(S0,round(o['s']-18)); return a,min(S1,a+36)
def voisins(o,n=1): return sorted([q for q in P if abs(by[q]['s']-o['s'])<12],key=lambda q:abs(by[q]['s']-o['s'])+(6 if by[q]['col'][:4]=='9505' else 0))[:n]
pri=[]
def essai(o,starts,n=1,ray=9):
    b=None; a,e=fen(o)
    for q in voisins(o,n):
        for d in starts:
            c=cam0(o); c[3:]+=d
            try: c1,i=libre(o,c,get(by[q],'hd'),P[q][0],a,e,ray)
            except Exception as x: continue
            if i[0]>=28 and i[1]<5 and(b is None or i[0]>b[1][0]): b=(c1,i,q)
            if b and b[1][0]>70: return b
    return b
G_=[np.radians(np.array(d,float)) for d in itertools.product((-20,20,-30,30,-10,10),(10,0,-10),(0,10,-10))]
def go(L,starts=None,n=2):
    k=0
    for o in L:
        if o['id'] in P: continue
        st=starts or ([p for p in sorted(pri,key=lambda p:abs(p[1]-o['s']))[:3]] and [p[0] for p in sorted(pri,key=lambda p:abs(p[1]-o['s']))[:3]])
        if not st: continue
        b=essai(o,st,n)
        if b: d=(b[0]-cam0(o))[3:]; P[o['id']]=b; pri.append((d,o['s'])); k+=1; print(round(o['s']),round(o['l']),b[1],np.degrees(d).round(1),flush=True)
        elif starts: print(round(o['s']),'-',flush=True)
    pickle.dump(P,open(FP,'wb')); return k
T=[min(Q,key=lambda o:abs(o['s']-s)) for s in(700,1100,860,1000,1600)]
for o in T:
    go([o],G_,1)
    if len(pri)>=2: break
for t in range(6):
    k=go(Q); print('tour',t,k,len(P),flush=True)
    if not k: break
