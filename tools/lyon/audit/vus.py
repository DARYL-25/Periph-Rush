# apparitions / disparitions réellement visibles (rien ne les cache)
import sys
from monde import *
M=charge()
for LV in sys.argv[1:]:
    D=json.load(open(f'poses{LV}.json')); C={}
    for e in D['E']:
        av,la=e[11],e[12]; d=np.hypot(av,la)
        if av<4 or d>298 or abs(la)>av*1.1+15: continue
        q=pt(e[15],5.)[0]; h=float(np.interp(e[15],np.arange(len(HS))*(5 if len(HS)<5000 else 1),HS)) if not callable(HS) else HS(e[15])
        c=[rayon(*M,q[0],h+2.0,q[1],e[5]+dx,e[6]+k,e[7]) for k in(.5,1.4) for dx in(-1.2,1.2)]
        if not all(c): print(LV,e[0],e[2],'s' if e[2][0]=='N' else 'u',e[3] if e[2][0]=='N' else e[4],'xyz',e[5:8],'joueur',e[15],'d',int(d),'caché',sum(map(bool,c)),'/4')
