from fac10 import *; from rs import vraiS
for i in(7,6,5,0,1):
    o=Q[i]; best=None
    for ds in(-15,-18,-12):
        for y in((-13,11,0),(-10,11,0),(-16,11,0)):
            c0=c1(o,y,ds,20.5); s=vraiS(c0)[0]; s0=max(S0,round(s-20)); C=[SI.detectAndCompute(gris(rect(get(by[j],'hd'),P[j][0],s0,s0+40,Y1,RES_)),None) for j in sorted([j for j in P if j!=o['id'] and abs(vraiS(P[j][0])[0]-s)<22],key=lambda j:abs(vraiS(P[j][0])[0]-s)-(4 if by[j]['col'][:4]=='9505' else 0))[:2]]+cibles(dict(o,s=s+4),s0,s0+40)[:1]
            c,inf=raffine(o,c0,C,s0,s0+40,rays=(5,2.5,1.2,.8))
            if best is None or inf[0]>best[1][0]: best=(c,inf,'9')
        if best[1][0]>50: break
    print(i,best[1],vraiS(best[0]),flush=True)
    if best[1][0]>=20 and best[1][1]<5: P[o['id']]=best; pickle.dump(P,open(FP,'wb'))
