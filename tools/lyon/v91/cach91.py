import sys;sys.path.insert(0,'/home/claude/audit')
from prol91 import *
H=[]
for b in branches():
    if b['k']!='part': continue
    P=np.array(b['P']).reshape(-1,3)[:,[0,2,1]]; s,l=sl(P[-1:,0],P[-1:,2]); k=int(s[0]//100); M=charge(max(0,k-7),min(358,k+8)); a=vues(P[-1],M,int(s[0]),R=420); o=min([z for _,z in a],default=999)
    if o>300: H.append(b['nom'])
    print(b['nom'],len(P)*4,len(a),o,end=' | ',flush=True); del M
J='/home/claude/periph-rush/js/lyon-branches-data.js'; t=open(J).read()
i=t.index('LY_BRANCHES = ')+14; e=t.index(';',i); B=json.loads(t[i:e])
for b in B:
    b.pop('h',None)
    if b['nom'] in H: P=b.pop('P'); b['h']=1; b['P']=P
open(J,'w').write(t[:i]+json.dumps(B,separators=(',',':'),ensure_ascii=False)+t[e:]); print('\ncachés',H)
