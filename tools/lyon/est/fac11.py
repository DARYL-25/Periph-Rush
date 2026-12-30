from fac10 import *
from rs import vraiS
def pt(px,py,bot): return (1265+px/13.76,(bot-py)/13.76-.3)
AL,AR,BL,BR=1324.2,1363.7,1277.6,1317.2; T_=30.5; B_=6.85
M={47:(2225,[(820,1815,AL,T_),(1335,1790,AR,T_),(822,2137,AL,B_),(1337,2127,AR,B_),(735,1822,BR,T_),(735,2142,BR,B_)]),
46:(1780,[(868,1377,AL,T_),(1402,1350,AR,T_),(870,1686,AL,B_),(1410,1682,AR,B_),(782,1380,BR,T_),(780,1690,BR,B_)]),
45:(1335,[(275,920,BL,T_),(792,912,BR,T_),(275,1243,BL,B_),(792,1240,BR,B_),(886,910,AL,T_),(888,1238,AL,B_)]),
44:(890,[(793,485,BR,T_),(876,492,AL,T_),(275,795,BL,B_),(783,800,BR,B_),(870,808,AL,B_),(1328,519,AR,T_)]),
43:(445,[(265,28,BL,T_),(265,350,BL,B_),(845,350,BR,B_),(835,10,BR,T_)])}
L=[]
for o in BYL if 0 else []: pass
for i in M:
    bot,q=M[i]; g0=float(np.median(ysol(np.linspace(1265,1385,2400)))); st=(c1(Q[i],(-12,11,0),-7,21),0,1265,1385); c=manuel(i,st,[(pt(a,b,bot),(s,y)) for a,b,s,y in q],pr=(9,1.,9,.6,.4,.4))
    s=vraiS(c)[0]; s0=max(S0,round(s-20)); C=[SI.detectAndCompute(gris(rect(get(by[j],'hd'),P[j][0],s0,s0+40,Y1,RES_)),None) for j in sorted([j for j in P if abs(vraiS(P[j][0])[0]-s)<26],key=lambda j:abs(vraiS(P[j][0])[0]-s))[:2]]
    c2,inf=raffine(Q[i],c,C,s0,s0+40,rays=(2.5,1.2,.8)) if C else (c,(0,99)); print(i,'s',vraiS(c),inf,vraiS(c2),flush=True)
    if inf[0]<25: c2=c;inf=(20,3.)
    P[Q[i]['id']]=(c2,inf,'m'); L.append(montre(rect(get(Q[i],'hd'),c2,1265,1385,32,.06),1265,.06))
pickle.dump(P,open(FP,'wb')); cv2.imwrite('/tmp/m.jpg',np.vstack(L),[1,88])
