from passe1 import *; from ortho import bande; import json
from collections import defaultdict
O=json.load(open(D+'pano.json')) if 0 else None
# toutes les photos Panoramax à droite de la M7
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pyproj import Transformer
fw=Transformer.from_crs(4326,2154,always_xy=True); inv=Transformer.from_crs(2154,4326,always_xy=True)
C=set()
for s in range(300,3300,40):
    for l in(0,40,80):
        X,Z,tx,tz=frame(G,np.array([float(s)])); x=X[0]-tz[0]*l+X0;y=Y0-(Z[0]+tx[0]*l); C.add((int(x//120),int(y//120)))
def q(c):
    a=inv.transform(c[0]*120-5,c[1]*120-5);b=inv.transform(c[0]*120+125,c[1]*120+125)
    r=subprocess.run(['curl','-s','-m','60',f'https://api.panoramax.xyz/api/search?bbox={a[0]:.6f},{a[1]:.6f},{b[0]:.6f},{b[1]:.6f}&limit=1000'],capture_output=True).stdout
    try: return json.loads(r).get('features',[])
    except Exception: return []
S={}
with ThreadPoolExecutor(6) as ex:
    for F in ex.map(q,C):
        for f in F: S[f['id']]=f
out=[]
for f in S.values():
    x,y=fw.transform(*f['geometry']['coordinates']); x-=X0;z=Y0-y; s,l=sl(np.array([x]),np.array([z])); p=f['properties']
    if 300<s[0]<3300 and -25<l[0]<110: out.append(dict(id=f['id'],x=x,z=z,s=float(s[0]),l=float(l[0]),t=p['datetime'][:10],lic=p.get('license'),az=p.get('view:azimuth'),pitch=p.get('pers:pitch'),roll=p.get('pers:roll'),fov=(p.get('pers:interior_orientation') or {}).get('field_of_view'),cam=(p.get('pers:interior_orientation') or {}).get('camera_model'),sd=f['assets']['sd']['href'],hd=f['assets']['hd']['href'],col=f.get('collection'),alt=f['geometry']['coordinates'][2] if len(f['geometry']['coordinates'])>2 else None))
json.dump(out,open(D+'pano_droite.json','w')); print(len(S),len(out))
g=defaultdict(list)
for o in out:
    if o['fov']==360: g[o['col'][:8]].append(o)
for c,v in sorted(g.items(),key=lambda q:-len(q[1]))[:24]: print(c,v[0]['t'],v[0]['lic'],v[0]['cam'],len(v),'s',round(min(o['s'] for o in v)),round(max(o['s'] for o in v)),'l med',round(np.median([o['l'] for o in v]),1),'pitch',v[0]['pitch'],v[0]['roll'])
