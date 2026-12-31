# axe : raccord du tunnel de Caluire (24 880, marche de 15 cm) et ligne de départ (pas irrégulier) lissés
import json,re,numpy as np
from scipy.ndimage import gaussian_filter1d as gf
from scipy.interpolate import CubicSpline
F='/home/claude/periph-rush/js/lyon-data.js'; t=open(F).read(); m=re.search(r'LY_AXE = (\[.*?\]);',t,re.S); A=np.array(json.loads(m[1])).reshape(-1,2); B=A.copy()
for c,r,s in((12440,40,9),):
    w=A[c-90:c+91]; g=lambda q:gf(q,s,axis=0,mode='nearest'); L=2*g(w)-g(g(w)); k=np.clip((r-abs(np.arange(-90,91)))/12,0,1)[:,None]; B[c-90:c+91]=w*(1-k)+L*k
i,j=17870,17903; P=B[i:j+1]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; B[i:j+1]=CubicSpline(d,P)(np.linspace(0,d[-1],j-i+1))
d=np.hypot(*np.diff(B,axis=0).T); print('écart max',np.abs(B-A).max(0),'pas',d[5:-2].min(),d[5:].max()); nd=max(len(x.split('.')[1]) if '.' in x else 0 for x in m[1].strip('[]').split(',')[:200]); print(nd)
open(F,'w').write(t.replace(m[1],'['+','.join(repr(round(float(v),nd)+0.) for v in B.ravel())+']'))
