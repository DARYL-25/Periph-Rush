import sys,json; sys.path.insert(0,'/home/claude/lynord')
from bake import *
from pyproj import Transformer; fw=Transformer.from_crs(4326,2154,always_xy=True); from collections import defaultdict
o=[]
for f in json.load(open(D+'pano_brut.json')):
    x,y=fw.transform(*f['geometry']['coordinates'][:2]); x-=X0;z=Y0-y; s,l=sl(np.array([x]),np.array([z])); p=f['properties']; io=p.get('pers:interior_orientation') or {}
    if 20900<s[0]<24930 and abs(l[0])<260: o.append(dict(id=f['id'],s=float(s[0]),l=float(l[0]),x=x,z=z,t=p['datetime'][:10],lic=p.get('license'),az=p.get('view:azimuth'),pitch=p.get('pers:pitch'),roll=p.get('pers:roll'),fov=io.get('field_of_view'),sd=f['assets']['sd']['href'],hd=f['assets']['hd']['href'],col=f['collection']))
json.dump(o,open(D+'pano_s.json','w')); g=defaultdict(list)
for q in o:
    if q['fov']==360: g[q['col'][:8]].append(q)
for c,v in sorted(g.items(),key=lambda q:-len(q[1]))[:30]: print(c,v[0]['t'],v[0]['lic'],len(v),'s',round(min(q['s'] for q in v)),round(max(q['s'] for q in v)),'l',round(np.percentile([q['l'] for q in v],10)),round(np.median([q['l'] for q in v]),1),round(np.percentile([q['l'] for q in v],90)))
