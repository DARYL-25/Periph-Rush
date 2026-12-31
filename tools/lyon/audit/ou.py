# où sont les poses fautives : (s,l) sur l'axe, écart de hauteur, obstacle touché
import sys,json,collections
from monde import *
from passe1 import sl
LV,F,K0,K1=sys.argv[1],sys.argv[2].split(','),int(sys.argv[3]),int(sys.argv[4]); D=json.load(open(f'poses{LV}.json'))['R']; M=charge(K0,K1,loin=False); C=collections.defaultdict(list)
for r in D:
    if not any(r[1].startswith(f) for f in F): continue
    s,l=sl(np.array([r[4]]),np.array([r[6]])); 
    if not(K0*100<s[0]<K1*100): continue
    c,g=sol(*M,r[4],r[6],r[5],.9); 
    if c<0 or abs(g-r[5])>.25: C[(r[1],int(s[0])//20*20)].append((round(float(l[0]),1),round(float(r[5]-g),2),c))
for k in sorted(C): print(k,len(C[k]),C[k][::max(1,len(C[k])//4)][:5])
