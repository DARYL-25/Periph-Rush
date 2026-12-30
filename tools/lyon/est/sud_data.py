# js/lyon-sud-data.js : murs, glissières, clôtures, haies du tronçon La Mulatière → Pierre-Bénite (tracés sur l'orthophoto, cotes LiDAR)
from quai_mesh import *
def ys(s,l):
    X,Z,tx,tz=[v[0] for v in frame(G,np.array([float(s)]))]; r=nd.map_coordinates(SPL,[[((Z+tx*l)-rz)*2],[((X-tz*l)-rx)*2]],order=1)[0]; return float(r)
import shapely
Q=shapely.union_all([DOM])
def y(s,l): return float(alt(s,l)) if Q.buffer(1.4).contains(Point(s,l)) and 3291<s<6459 else ys(s,l)
def lig(p,pas=5.):
    L=LineString(p); n=max(1,int(np.ceil(L.length/pas))); q=[L.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]; Y=nd.gaussian_filter1d(np.array([y(*a) for a in q]),1,mode='nearest'); return [[round(a[0],1),round(a[1],2),round(float(b),2)] for a,b in zip(q,Y)]
o3=[(4050,13.35),(4058,14.1),(4070,14.6),(4087,15.4),(4110,16.6),(4150,18.3),(4180,19.7),(4190,20.6),(4205,22),(4215,23.2),(4225,25.9),(4232,29.5),(4238,33.7),(4243,38.3),(4247,44.1),(4249,50.1),(4250.2,56)]
i3=[(4220,14.7),(4228,16.7),(4236,20.7),(4243,26.2),(4248,32.2),(4252,39.7),(4254,47.7),(4255.3,56)]
MU=dict(
 tag=[(2.3,[(3300,27.3),(3480,27.3),(3570,27.3),(3578,28.6)]),(3.5,[(3777,14.75),(3803,14.5),(3893,14.35)]),(2.2,[(3893,14.5),(3893.1,22)]),(2.0,[(3936,22.5),(3936.1,36)]),(1.9,[(3935,36),(3960,36)]),
      (2.7,[(4640,15.3),(4760,15.1),(4900,15),(4960,15.1),(4980,16),(5000,16.9),(5020,18.6),(5040,19.7),(5060,20.7),(5080,21),(5200,20.9),(5262,21),(5275,22.5),(5290,27),(5310,34),(5330,44)]),(1.6,[(4384,18.7),(4436,18.9)])],
 gab=[(2.1,[(4088,16.7),(4110,17.8),(4150,19.5),(4181,21)])],
 dba=[(.84,o3),(.8,[(5555,18.1),(5600,18),(5700,17.3),(5800,16.2),(5850,14.5),(5905,13.8),(5925,13.6)]),(.8,[(5000,15.4),(5015,16.7),(5040,18.1),(5070,18.4),(5200,18.7),(5245,18.7),(5262,19.2),(5268,19.7)]),(.8,[(4276.3,49.9),(4280,43.2),(4285,36.2),(4292,29.7),(4300,25.3),(4310,22.3),(4320,20.6),(4330,19.1),(4345,17.8)])],
 gli=[(.75,i3),(.75,[(4260,55),(4262,49.6),(4266,41.6),(4272,32.6),(4280,25.1),(4290,19.1),(4300,15.9),(4311,14.6)]),(.75,[(5268,19.8),(5275,20.7),(5290,24.4),(5305,30.4),(5320,38.4),(5330,44.4),(5336,47.4)]),
      (.75,[(5930,14.3),(5945,14.9),(5960,15.5),(5990,16.3),(6020,17),(6190,17.3),(6240,17.7),(6270,18.6),(6300,20.3),(6330,23.1),(6345,25.8),(6360,30),(6380,36),(6400,43.4),(6420,54),(6430,60)]),(.75,[(5556,18.2),(5530,19.8),(5520,21.8),(5510,25.5),(5500,31),(5495,36)][::-1])],
 clo=[(1.6,[(3300,14.0),(3420,14.0),(3590,14.0)]),(1.4,[(3720,14.6),(3736,14.6)]),(1.8,[(4185,24.4),(4205,26),(4215,28),(4226,31),(4234,36)]),(1.7,[(4440,19.6),(4500,19),(4570,17),(4640,15.4)]),(1.8,[(5996,21),(6050,20.6),(6180,21.2),(6206,24.2),(6320,29.4),(6326,30.6)]),(1.7,[(5640,24.6),(5700,24),(5780,23.6)])])
rg=np.random.default_rng(11); H=[]
def haie(s0,s1,f,h,pas=.9,j=.35):
    for s in np.arange(s0,s1,pas): l=float(f(s) if callable(f) else f)+rg.normal(0,j); H.append([round(float(s+rg.normal(0,.2)),1),round(l,2),round(y(s,l) if l>12 else float(np.interp(s,np.arange(len(T['hS'])),T['hS']))-.05,2),round(float(h*rg.uniform(.75,1.25)),2)])
for d in(-.55,.55): haie(5148,5712,lambda s:float(np.interp(s,np.arange(len(T['NI'])),T['NI']))/2-.35+d,1.5,1.05,.12)
haie(4214,4308,lambda s:15.6+rg.uniform(0,3),.9,.8,.5); haie(4360,4640,lambda s:float(T['SR'][int(s)])+3.6,1.3,1.3,.4); haie(4066,4088,17.6,1.1); haie(3640,3692,lambda s:15.6,1.4,1.,.5)
haie(5560,5640,lambda s:20.4,1.8,1.1,.7); haie(5640,5930,lambda s:19.4 if s<5820 else 17.6,1.3,1.2,.8); haie(5505,5560,lambda s:float(np.interp(s,[5505,5512,5525,5560],[30,26,23,21.5])),2.0,.9,.8); haie(5965,6070,lambda s:19.6,1.1,1.3,.7); haie(4640,4985,lambda s:14.4,.7,2.2,.25)
haie(5715,5930,lambda s:-15,.01,400)
H=[h for h in H if h[3]>.05]; H.sort()
def eau():
    from shapely.geometry import shape,box as bx; import subprocess
    f=D+'eau_large.json'
    if not os.path.exists(f):
        import sys; sys.path.insert(0,'/tmp'); from wfs import wfs; wfs('BDTOPO_V3:surface_hydrographique',(840600,6507500,846500,6515200),f)
    P=[]
    for q in json.load(open(f)):
        g=shape(q['geometry'])
        for p in(g.geoms if hasattr(g,'geoms') else[g]):
            if p.area<800: continue
            w=lambda c:[(a[0]-X0,Y0-a[1]) for a in c.coords]; P.append(Polygon(w(p.exterior),[w(i) for i in p.interiors if Polygon(i).area>150]).buffer(0))
    U=shapely.union_all(P).intersection(bx(-1500,2100,3200,9000)).buffer(1.5).simplify(1.2); V=[];I=[]
    for p in(U.geoms if hasattr(U,'geoms') else[U]):
        if p.area<500: continue
        pts=np.array(p.exterior.coords)[:-1]; ends=[len(pts)]
        for h in p.interiors: pts=np.r_[pts,np.array(h.coords)[:-1]]; ends.append(len(pts))
        t=ec.triangulate_float64(pts,np.array(ends,np.uint32)).reshape(-1,3); a,b,c=pts[t[:,0]],pts[t[:,1]],pts[t[:,2]]; cr=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]); t=np.where((cr>0)[:,None],t[:,::-1],t); I+=(t+len(V)//2).ravel().tolist(); V+=[round(float(v),1) for v in pts.ravel()]
    print('eau',len(V)//2,len(I)//3); return [V,I]
o={k:[[h,lig(p)] for h,p in v] for k,v in MU.items()}
open('/home/claude/periph-rush/js/lyon-sud-data.js','w').write('// généré par tools/lyon/sud : murs, glissières, clôtures (hauteur, [abscisse, latéral, cote]) et haies\nexport const LS_MURS = '+json.dumps(o,separators=(',',':'))+';\nexport const LS_HAIES = '+json.dumps([v for h in H for v in h],separators=(',',':'))+';\nexport const LS_EAU = '+json.dumps(eau(),separators=(',',':'))+';\n'); print(len(H),os.path.getsize('/home/claude/periph-rush/js/lyon-sud-data.js'))
