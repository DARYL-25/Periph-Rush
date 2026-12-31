# entrée depuis l'anneau de Saint-Clair : le chemin est posé sur le dessus du tablier
import json
from monde import *
import scipy.ndimage as nd
F='/home/claude/periph-rush/js/lyon-branches-data.js'; s=open(F).read(); i,j=s.index('= [')+2,s.rindex(']')+1; L=json.loads(s[i:j]); M=charge(233,240,loin=False); b=[b for b in L if b['nom']=='E16'][0]; P=np.array(b['P']).reshape(-1,3)
g=np.array([sol(*M,p[0],p[1],p[2],.95)[1] for p in P]); P[:,2]=nd.gaussian_filter1d(np.where(abs(g-P[:,2])<1.3,g,P[:,2]),.8,mode='nearest'); b['P']=[round(float(v),2)+0. for v in P.ravel()]; open(F,'w').write(s[:i]+json.dumps(L,ensure_ascii=False,separators=(',',':'))+s[j:])
