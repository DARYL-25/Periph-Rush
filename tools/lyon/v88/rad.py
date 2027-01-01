import csv,json,numpy as np
from pyproj import Transformer
T=Transformer.from_crs(4326,2154,always_xy=True); A=np.array(json.load(open('ax.json')))
def pr(lo,la):
    x,y=T.transform(lo,la); x-=841700; z=6516900-y; d=np.hypot(A[:,0]-x,A[:,1]-z); i=d.argmin(); lat=(x-A[i,0])*-A[i,4]+(z-A[i,1])*A[i,3]; return i*5,round(float(d[i])),round(float(lat)),x,z
for r in csv.DictReader(open('r18.csv')):
    try: s,d,l,_,_=pr(float(r['longitude']),float(r['latitude']))
    except Exception as e: continue
    if d<120: print('18',s,d,l,{k:v for k,v in r.items() if v and k not in('latitude','longitude')})
for f in json.load(open('r17.geojson'))['features']:
    try: c=f['geometry']['coordinates']; s,d,l,_,_=pr(*c[:2])
    except Exception: continue
    if d<120: print('17',s,d,l,f['properties'])
