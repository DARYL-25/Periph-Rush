from reste import *
from chemins import gf,couches
D=pickle.load(open('flux.pkl','rb')); P=D['Q:F1']; L=D['Q:F0']; T=[]
def ligne(u0,u1,Pm): return Pm[u0//2:u1//2+1]
for nom,u0,u1,g,d in(('A43',3286,3374,-5.6,5.9),('rue',3814,3858,-5.6,5.9),('LC',7780,7838,-3.0,5.2)):
    Q=ligne(u0,u1,P); s,l=sl(Q[:1,0],Q[:1,2]); q=Q[::2]; T.append(dict(s=int(s[0]),g=g,d=d,voies=[-1.65,1.65] if nom!='LC' else [-1.7],P=[round(float(v),2) for v in q.ravel()]))
Q=dens(pickle.load(open('chemins5.pkl','rb'))['b:X10'],2.)[0][200:217:2]; T.append(dict(s=14562,g=-5.3,d=2.4,voies=[],P=[round(float(v),2) for v in Q.ravel()]))
F='/home/claude/periph-rush/js/lyon-bron-data.js'; S=open(F).read(); S=re.sub(r'export const LB_TABLIERS.*\n','',S); open(F,'w').write(S.rstrip()+'\nexport const LB_TABLIERS = '+json.dumps(T,separators=(',',':'))+';\n'); print([(t['s'],len(t['P'])//3) for t in T])
