# photos Panoramax : abscisse et latéral
import json,numpy as np
from pyproj import Transformer
import pickle; from scipy.spatial import cKDTree
G=pickle.load(open('/home/claude/lyon9/axeG.pkl','rb'))[0]; K=cKDTree(np.c_[G[1],G[2]])
def sl(x,z):
    d,i=K.query(np.c_[x,z]); a=np.clip(i,1,len(G[1])-2); tx,tz=G[1][a+1]-G[1][a-1],G[2][a+1]-G[2][a-1]; n=np.hypot(tx,tz); return i,((z-G[2][i])*tx-(x-G[1][i])*tz)/n
fw=Transformer.from_crs(4326,2154,always_xy=True); o=[]
F=json.load(open('/home/claude/lyon9/pano_brut.json')); c=np.array([f['geometry']['coordinates'][:2] for f in F]); X,Y=fw.transform(c[:,0],c[:,1]); x,z=X-841700,6516900-Y; s,l=sl(x,z)
for f,x_,z_,s_,l_ in zip(F,x,z,s,l):
    p=f['properties']; o.append(dict(id=f['id'],s=float(s_),l=float(l_),x=float(x_),z=float(z_),t=p['datetime'][:10],lic=p.get('license'),az=p.get('view:azimuth'),fov=(p.get('pers:interior_orientation') or {}).get('field_of_view'),sd=f['assets']['sd']['href'],hd=f['assets']['hd']['href'],col=f.get('collection')))
json.dump(o,open('/home/claude/lyon9/pano_s.json','w'))
from collections import Counter
for a,b in((30700,31400),(31400,31800),(31800,33200),(33200,35050),(35050,35900)): print(a,b,Counter((q['t'][:7],q['lic'][:8],q['fov'],q['col'][:8],q['sd'].split('/')[2][:24]) for q in o if a<q['s']<b and abs(q['l'])<26).most_common(9))
