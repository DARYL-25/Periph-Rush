from fac10 import *; from rs import vraiS
L=[]
i=35; o=Q[i]; c=P[o['id']][0]; pp=[((s,y),(s-6.5,y-3.6)) for s in(1082,1095,1110) for y in(5,15,27)]
c2=manuel(i,(c,0,1070,1115),pp,pr=(9,2.,9,.3,.3,.3)); s=vraiS(c2)[0]; s0=round(s-20); C=[SI.detectAndCompute(gris(rect(get(by[j],'hd'),P[j][0],s0,s0+40,Y1,RES_)),None) for j in sorted([j for j in P if by[j]['col'][:4]=='d2b8'],key=lambda j:abs(vraiS(P[j][0])[0]-s))[:3]]
c3,inf=raffine(o,c2,C,s0,s0+40,rays=(1.5,1.,.8)); print(vraiS(c),vraiS(c2),inf,vraiS(c3)); 
if inf[0]>15: c2=c3
P[o['id']]=(c2,inf if inf[0]>15 else (20,3.),'m'); pickle.dump(P,open(FP,'wb'))
for i,c in((35,c2),(34,P[Q[34]['id']][0])): L.append(montre(rect(get(Q[i],'hd'),c,1065,1115,32,.04),1065,.04))
j=min([j for j in P if by[j]['col'][:4]=='d2b8'],key=lambda j:abs(vraiS(P[j][0])[0]-1092)); L.append(montre(rect(get(by[j],'hd'),P[j][0],1065,1115,32,.04),1065,.04)); L.append(L[0]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(L[:2]),np.hstack(L[2:])]),[1,85])
