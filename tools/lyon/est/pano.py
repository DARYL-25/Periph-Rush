import json,subprocess,math
from shapely.geometry import LineString,Point
from shapely.ops import unary_union
from pyproj import Transformer
R=json.load(open('/home/claude/lyon/routes.json')); inv=Transformer.from_crs(2154,4326,always_xy=True); fw=Transformer.from_crs(4326,2154,always_xy=True)
L=[(f['properties']['nom_collaboratif_gauche'] or '',LineString([p[:2] for p in f['geometry']['coordinates']])) for f in R if f['properties']['cpx_numero'] in('M6','M7')]
U=unary_union([l for _,l in L]); seen={}
x0,y0,x1,y1=U.bounds
import itertools
cells=set()
for _,l in L:
    for d in range(0,int(l.length)+60,60): p=l.interpolate(min(d,l.length)); cells.add((int(p.x//150),int(p.y//150)))
def q(c):
    a=inv.transform(c[0]*150-15,c[1]*150-15);b=inv.transform(c[0]*150+165,c[1]*150+165)
    r=subprocess.run(['curl','-s','-m','50',f'https://api.panoramax.xyz/api/search?bbox={a[0]:.6f},{a[1]:.6f},{b[0]:.6f},{b[1]:.6f}&limit=1000'],capture_output=True).stdout
    try: return json.loads(r).get('features',[])
    except Exception: return []
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(6) as ex:
    for F in ex.map(q,cells):
        for f in F: seen[f['id']]=f
out=[]
for f in seen.values():
    p=Point(fw.transform(*f['geometry']['coordinates'])); d=U.distance(p)
    if d<14:
        pr=f['properties']; out.append(dict(id=f['id'],x=p.x,y=p.y,d=round(d,1),t=pr['datetime'][:10],lic=pr.get('license'),az=pr.get('view:azimuth'),fov=(pr.get('pers:interior_orientation') or {}).get('field_of_view'),sd=f['assets']['sd']['href'],hd=f['assets']['hd']['href'],col=f.get('collection')))
json.dump(out,open('/home/claude/lyon/pano_route.json','w'))
from collections import Counter
print(len(seen),len(out)); print(Counter((o['t'][:7],o['lic'],o['fov'],o['col'][:8]) for o in out).most_common(30))
