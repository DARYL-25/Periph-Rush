# Contours des régions (IGN Admin Express, Licence Ouverte, via github.com/gregoiredavid/france-geojson) → js/regions-data.js
# python3 tools/regions.py regions-avec-outre-mer.geojson
import json, sys, math
from shapely.geometry import shape, Polygon, MultiPolygon
from shapely.ops import transform
K = {'24': 'cvl', '27': 'bfc', '28': 'nor', '32': 'hdf', '44': 'ge', '52': 'pdl', '53': 'bre', '75': 'na', '76': 'occ', '84': 'ara', '93': 'paca', '94': 'cor', '01': '971', '02': '972', '03': '973', '04': '974', '06': '976'}
out = {}
for f in json.load(open(sys.argv[1]))['features']:
    k = K.get(f['properties']['code'])
    if not k: continue
    g = shape(f['geometry']); la = math.cos(math.radians(g.centroid.y)); g = transform(lambda x, y: (x * la, -y), g).buffer(0)
    P = list(g.geoms) if isinstance(g, MultiPolygon) else [g]; mx = max(p.area for p in P); g = MultiPolygon([Polygon(p.exterior) for p in P if p.area > mx * .012]); x0, y0, x1, y1 = g.bounds
    s = min(30 / (x1 - x0), 25 / (y1 - y0)); g = transform(lambda x, y: ((x - (x0 + x1) / 2) * s, (y - (y0 + y1) / 2) * s), g).buffer(.35).buffer(-.35).simplify(.16)
    d = ''
    for p in (g.geoms if isinstance(g, MultiPolygon) else [g]): d += 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in p.exterior.coords[:-1]) + 'Z'
    out[k] = d; print(k, len(d))
open('js/regions-data.js', 'w').write('// Contours simplifiés des régions (tools/regions.py) — © IGN Admin Express, Licence Ouverte. Boîte 30 × 25 centrée sur (0, 0).\nexport const REGIONS_TRACES = ' + json.dumps(out) + ';\n')
