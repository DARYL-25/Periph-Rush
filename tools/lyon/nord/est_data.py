# js/lyon-nord-data.js : murs, glissières, clôtures, haies ; sorties, voies animées et stationnement pour quai_data.py
from quai_mesh import *; import shapely, releve as RV
def ys(s,l):
    X,Z,tx,tz=[v[0] for v in frame(G,np.array([float(s)]))]; r=nd.map_coordinates(SPL,[[((Z+tx*l)-rz)*2],[((X-tz*l)-rx)*2]],order=1,mode='nearest')[0]; return float(r)
Q=DOM.buffer(1.4); DV=DOM.buffer(.25); DV2=DOM.buffer(1.7)
import murs_soie as MS
def y(s,l):
    if l<0 and 21000<=s<24900 and l>float(T['NO'][int(s)])-1.5: return float(T['hN'][int(s)])-.05
    if 0<l<47.5 and np.isfinite(MS.pied(MS.WR,s)): return float(alt(s,min(l,float(MS.pied(MS.WR,s))-.6)))-.05
    return float(alt(s,l)) if Q.contains(Point(s,l)) else ys(s,l)
def lig(p,pas=5.,dy=0):
    L=LineString(p); n=max(1,int(np.ceil(L.length/pas))); q=[L.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]; Y=nd.gaussian_filter1d(np.array([y(*a) for a in q]),1,mode='nearest'); return [[round(a[0],1),round(a[1],2),round(float(b)+dy,2)] for a,b in zip(q,Y)]
off=lambda P,d,a=0,b=1e9:[(s,l+d) for s,l in P if a<=s<=b]
im=lambda P,a,b,d=0,pas=12.: [(float(x),float(np.interp(x,*np.array(P).T))+d) for x in np.r_[np.arange(a,b,pas),b]]
def lin(L,H,pas=9.):   # mur de hauteur variable, en tronçons
    o=[]; L=np.array(L,float); hs=np.interp(np.linspace(0,1,64),np.linspace(0,1,len(H)),H)
    n=max(1,int((L[-1,0]-L[0,0])/pas)); t=np.linspace(L[0,0],L[-1,0],n+1)
    for u,(p,q) in enumerate(zip(t[:-1],t[1:])): h_=float(hs[int((u+.5)/n*63)]); h_=2.29 if 2.29<h_<2.65 else 3. if 2.65<=h_<3 else h_; o.append((round(h_,2),[(float(p),float(np.interp(p,*L.T))),(float(q),float(np.interp(q,*L.T)))]))
    return o
import murs_soie as MS
def tg(L,H): return lin(L,H,24.)
MU=dict(tag=tg([(22166,20.4),(22242,20.6)],[2.2,2.2]),gab=[],
 dba=[(.84,[(q,l+.45) for q,l in ck(D1[4:9])]),(.84,dec(ck(D1[1:4]),.45)[4:]),(.84,[(21118.6,11.),(21150,14.),(21170,15.9),(21200,16.3),(21240,16.7)]),
  (.84,[(22414.6,15),(22418,16.4),(22424.4,22.2),(22429,28.4),(22433.6,34.6),(22436.5,41.5),(22439.4,53)]),
  (.84,[(23331.5,10.2),(23345,10.7)]),(.84,[(23440,20),(23478,20),(23490,18.8),(23501.5,17.3),(23524.5,15.5),(23550,13)]),
  (.84,[(23430,33),(23472.7,34.6),(23497,34.2),(23509.5,35.4)]),(.84,dec([(23333,20.6),(23340,21.3),(23375,26),(23406,31)],.35)),
  (.84,[(23880,27),(23880,27.1)][:0] or [(24056,18.8),(24100,13.9),(24108,13.2)]),(.84,dec(ck(D6[2:]),.4)),(.84,dec(ck(D7[4:9]),.45)),(.84,[(24230,10.75),(24416,10.4)]),(.84,[(24401,22),(24415.5,16.6),(24426,14.6)])],
 gli=[(.75,dec(ck(E1L[2:8]),-.5)),(.75,[(21530,24.8),(21550,23.2),(21570,22)][:0] or dec(ck(E1R[2:8]),.5)),(.75,dec(ck(D2[6:]),.5)),(.75,dec(ck(D3b[3:]),.4)),(.75,dec(ck(G3[20:26]),-.4)),(.75,[(23516.5,25.9),(23550,24.6),(23594,24.4)]),(.75,dec(ck(D5[1:]),.4)),(.75,dec(ck(G6[1:6]),-.5)),(.75,dec(ck(G7[1:4]),-.5)),(.75,[(21000,16.4),(21050,20),(21100,30.2)]),(.75,[(22336,18.6),(22360,20)][:0] or [(23700,18),(23752,17.),(23790,16.6)])],
 clo=[(1.8,[(21740,30),(21800,31),(21826,28)]),(1.6,[(22020,20.6),(22160,20.8)]),(1.8,[(24030,28.6),(24050,24.6),(24090,26.8)])])
MU['clo']=[c for c in MU['clo'] if c[1]]
rg=np.random.default_rng(23); H=[]
TS=np.arange(len(T['hS']))
def haie(s0,s1,f,h,pas=.9,j=.35,dy=0,prox=0):
    for s in np.arange(s0,s1,pas):
        l=float(f(s) if callable(f) else f)+rg.normal(0,j)
        if DV.contains(Point(s,l)): continue
        H.append([round(float(s+rg.normal(0,.2)),1),round(l,2),round((y(s,l) if not prox else float(np.interp(s,TS,T['hS'])))-.05+dy,2),round(float(h*rg.uniform(.7,1.3)),2)])
brg=lambda s:float(T['BR'][int(s)]); 
for u,v,l,h in((21475,21500,17.,.9),(21655,21700,21.4,1.3),(21710,21820,21,1.6),(21850,21880,20,2.),(22440,22640,17.,1.2),(23504,23600,23.6,1.2),(23530,23610,23.,1.),(23745,23800,18.4,.9),(24004,24028,26.4,1.1),(24256,24300,34,.9)): haie(u,v,l,h)
haie(23700,23800,lambda s:-10.6,1.2)
AB=[]
def arbu(s0,s1,f,h,pas,dy=0,r=1.5):
    for s in np.arange(s0,s1,pas):
        l=float(f(s) if callable(f) else f)+rg.normal(0,.25); q=s+rg.normal(0,.4)
        if DV2.contains(Point(q,l)): continue
        X,Z,tx,tz=[v[0] for v in frame(G,np.array([q]))]; AB.append([round(float(q),1),round(float(X-tz*l),1),round(y(q,l)+dy,1),round(float(Z+tx*l),1),round(float(h*rg.uniform(.8,1.25)),1),round(float(r*rg.uniform(.85,1.2)),1),3])
rgu=lambda a,b:rg.uniform(a,b)
rgu=lambda a,b:rg.uniform(a,b)

arbu(21130,21230,lambda s:31+rgu(0,14),4.,3.2,0,2.); arbu(21305,21350,lambda s:18.5+rgu(0,8),3.4,3.4,0,2.); arbu(21660,21826,lambda s:23+rgu(0,3),3.2,3.,0,1.8); arbu(21846,21925,lambda s:19.5+rgu(0,8),2.4,3.4,0,2.); arbu(22440,22650,lambda s:18.5+rgu(0,10),2.,4.,0,2.2); arbu(22660,22700,lambda s:18+rgu(0,10),2.4,5.,0,2.4)
arbu(22835,22930,lambda s:20+rgu(0,14),2.2,5.5,0,2.6); arbu(23085,23220,lambda s:brg(s)+4.5+rgu(0,12),1.7,4.6,0,2.2); arbu(23455,23520,lambda s:37+rgu(0,3),2.4,3.6,0,2.); arbu(23608,23650,lambda s:40+rgu(0,6),2.6,3.4,0,2.); arbu(23700,23760,lambda s:24.5+rgu(0,2.5),2.6,3.,0,1.8)
arbu(24060,24110,lambda s:22+rgu(0,4),3.,3.2,0,2.); arbu(24400,24446,lambda s:23+rgu(0,14),2.,4.4,0,2.3); arbu(22440,22640,lambda s:-17-rgu(0,8),3.,3.2,0,2.); arbu(22700,22705,lambda s:-20,3.,3.2,0,2.); arbu(23150,23230,lambda s:-17-rgu(0,8),2.4,4.,0,2.); arbu(21670,21900,lambda s:-21-rgu(0,6),3.2,3.2,0,1.9)
json.dump(AB,open(D_+'arbustes.json','w'))
H.sort(); o={k:[[h,lig(p)] for h,p in v] for k,v in MU.items()}
nz=lambda o: {k:nz(v) for k,v in o.items()} if isinstance(o,dict) else [nz(v) for v in o] if isinstance(o,(list,tuple)) else o if isinstance(o,str) or o is None else (o+0. if o else 0)
open('/home/claude/periph-rush/js/lyon-nord-data.js','w').write('// généré par tools/lyon/nord : murs, glissières, clôtures (hauteur, [abscisse, latéral, cote]) et haies\nexport const LN_MURS = '+json.dumps(nz(o),separators=(',',':'))+';\nexport const LN_HAIES = '+json.dumps(nz([v for h in H for v in h]),separators=(',',':'))+';\n')
# sorties
SO=[]
for nom,o_,t,za,n,fin,ga,da in SORTIES:
    ga,da=np.array(ga),np.array(da); e=min(ga[-1][0],da[-1][0]); L=[o_-6,o_,o_+t]+[s for s in range(int((o_+t)//10+1)*10,int(n),10)]+[s for s in range(int(n),int(e)+1,3)]; P=[]
    n0=za
    for s in L:
        em=1.3+3.5*3; g=float(np.interp(s,[n0,ga[0][0],*ga[1:,0]],[em+.05,*ga[:,1]])); d=float(np.interp(s,*da.T)); P.append([s,round(max(em+.05,g),2),round(max(em+.1,d-.4),2),None if s<n-12 else round(float(alt(s,(np.interp(s,*ga.T)+np.interp(s,*da.T))/2)),2)])
    SO.append(dict(nom=nom,o=o_-6,t=t,n=n0,b=n,fin=fin,w=4,route='la bretelle du périphérique',P=P))
def vo(P,pas=6.):
    L=LineString(P); n=int(L.length/pas)+1; o=[]; q=[L.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]; Y=nd.gaussian_filter1d(np.array([y(*a) for a in q]),1.2,mode='nearest'); [o.extend((round(a[0],1),round(a[1],2),round(float(b)+.03,2))) for a,b in zip(q,Y)]; return o
VOI={}
# stationnement
PK=[]
def rang(s0,s1,l,pas,p,ang,dy=0,uti=0):
    for s in np.arange(s0,s1,pas):
        if rg.random()<p: PK.append((round(float(s),1),round(float(l(s) if callable(l) else l),2),round(y(s,l(s) if callable(l) else l)+.04+dy,2),1 if rg.random()<uti else 0,ang))
rang(23882,23926,26.6,2.6,.55,1.5708); rang(23894,23940,39.6,2.6,.5,1.5708); rang(24028,24031,lambda s:39,9,0,0)
json.dump(dict(sorties=nz(SO),voies=VOI,parc=nz(PK)),open(D_+'quai_est.json','w')); print({k:len(v) for k,v in o.items()},len(H),[ (q['nom'],q['P'][-1]) for q in SO],len(PK))
