# js/lyon-par-data.js : murs, glissières, clôtures, haies ; sorties, voies animées et stationnement pour quai_data.py
from quai_mesh import *; import shapely, releve as RV
def ys(s,l):
    X,Z,tx,tz=[v[0] for v in frame(G,np.array([float(s)]))]; r=nd.map_coordinates(SPL,[[((Z+tx*l)-rz)*2],[((X-tz*l)-rx)*2]],order=1,mode='nearest')[0]; return float(r)
Q=DOM.buffer(1.4)
def y(s,l): return float(alt(s,l)) if Q.contains(Point(s,l)) else ys(s,l)
def lig(p,pas=5.,dy=0):
    L=LineString(p); n=max(1,int(np.ceil(L.length/pas))); q=[L.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]; Y=nd.gaussian_filter1d(np.array([y(*a) for a in q]),1,mode='nearest'); return [[round(a[0],1),round(a[1],2),round(float(b)+dy,2)] for a,b in zip(q,Y)]
off=lambda P,d:[(s,l+d) for s,l in P]
kd=lambda a,b,d=.5:[(x,float(np.interp(x,*np.array(KD).T))+d) for x in np.r_[np.arange(a,b,12.),b]]
kg=lambda a,b,d=0:[(x,float(np.interp(x,*np.array(KG).T))+d) for x in np.r_[np.arange(a,b,12.),b]]
MU=dict(
 tag=[(2.3,[(11312,-25.6),(11420,-25.4),(11560,-25.3),(11700,-26.2)]),(2.4,[(11704,-26.4),(11850,-27.2),(11990,-28.6)]),(2.6,[(12100,-28.2),(12190,-28.6)]),(1.1,[(10992,22.2),(11060,22.1),(11180,22.1)]),(2.2,[(13141,22.6),(13186,22.8)]),(2.5,[(12040,33.9),(12108,33.9)])],
 gab=[],
 dba=[(.8,[(11182,22.1),(11224,22.1)]),(.6,[(11262,22.2),(11318,22.3)]),(.84,[(10748,17.8),(10763,18.2),(10775,20.6),(10786,25.2),(10796,30.8)])],
 gli=[(.75,off(D1[4:],.6)),(.75,[(10806,15.4),(10812,14.2),(10820,12.9),(10830,12.2)]),(.75,[(11512,18.3),(11536,17.7),(11700,17.7),(11900,17.7)]),(.75,kd(11904,12050)),(.75,kd(12052,12255)),(.75,kd(12402,12494)),(.75,kd(12538,12621)),(.75,kd(12664,12776)),(.75,kd(12806,13028)),(.75,kd(13056,13092,.8)),(.75,kd(13143,13186)),(.75,[(13242,20.3),(13286,19.8)]),
      (.75,[(12412,32.4),(12426,40),(12442,50)]),(.75,[(12386,31.4),(12407,37.4),(12428,48)]),(.75,[(12494,42.6),(12499.4,33),(12504,27.8),(12509,25.6)]),(.75,[(12516,33.8),(12526,28),(12534,26)]),(.75,[(12731,46),(12745,38),(12761,29.6),(12774,25)]),(.75,[(12745.5,48),(12758,39.8),(12771,33.4),(12790,30)]),(.75,[(13060,31.6),(13069,38),(13080,46)]),(.75,[(13116,29),(13138,33),(13155,35.4),(13178,40),(13190,43.6)]),
      (.75,[(13286,34.6),(13293,27.6),(13301,21),(13307,18)]),(.75,[(13312,26),(13324,24.2),(13348,23),(13372,22.1),(13400,20.6)]),(.75,[(13402,20.4),(13440,19.6),(13480,18),(13500,17.4)]),(.75,[(13722,22.2),(13748,21.6),(13800,20.8 if 0 else 20.6)]),(.75,[(12030,-16),(12200,-15.8),(12450,-15.6),(12700,-15.6),(12900,-15.4),(13000,-15.8),(13110,-16.4),(13160,-16.6)])],
 clo=[(1.4,[(11226,22.6),(11260,22.6)]),(1.3,[(11262,22.6),(11318,22.8)]),(1.8,[(12282,29.8),(12300,29),(12350,29.4),(12372,29.8)]),(1.9,[(11404,45),(11414,45)]),(1.7,[(11640,37.4),(11676,37.4)])])
MU['clo']=[c for c in MU['clo'] if c[1]]
rg=np.random.default_rng(23); H=[]
TS=np.arange(len(T['hS']))
def haie(s0,s1,f,h,pas=.9,j=.35,dy=0,prox=0):
    for s in np.arange(s0,s1,pas):
        l=float(f(s) if callable(f) else f)+rg.normal(0,j); H.append([round(float(s+rg.normal(0,.2)),1),round(l,2),round((y(s,l) if not prox else float(np.interp(s,TS,T['hS'])))-.05+dy,2),round(float(h*rg.uniform(.7,1.3)),2)])
haie(11010,11400,13.2,.35,2.2,.1,.1); haie(11520,12040,lambda s:18.9+.8*np.sin(s*.7),.5,.8,.5); haie(11520,12040,20.6,.55,1.1,.7); haie(12400,12500,28.4,.4,1.2,1.2); haie(12670,12770,27.4,.45,1.2,1.4); haie(12860,13030,30.4,.45,.9,.6); haie(13142,13188,22,.4,1.1,.6)
AB=[]
def arbu(s0,s1,f,h,pas,dy=0,r=1.5):
    for s in np.arange(s0,s1,pas):
        l=float(f(s) if callable(f) else f)+rg.normal(0,.25); q=s+rg.normal(0,.4); X,Z,tx,tz=[v[0] for v in frame(G,np.array([q]))]; AB.append([round(float(q),1),round(float(X-tz*l),1),round(y(q,l)+dy,1),round(float(Z+tx*l),1),round(float(h*rg.uniform(.8,1.25)),1),round(float(r*rg.uniform(.85,1.2)),1),3])
rgu=lambda a,b:rg.uniform(a,b)
arbu(11408,11505,lambda s:22.6+rgu(0,1.2),3.0,3.2,0,1.6); arbu(11520,12040,lambda s:20.5+rgu(0,2.6),2.4,5.2,0,1.6); arbu(12100,12250,lambda s:35+rgu(0,5),3.6,2.6,0,2.2); arbu(12380,12440,lambda s:float(np.interp(s,[12380,12440],[33,56])),2.4,2.2,0,1.5)
arbu(12845,13050,lambda s:33.2+rgu(0,3),5.4,3.4,0,1.8); arbu(12848,13050,lambda s:36+rgu(0,3),3.4,3.0,0,1.5); arbu(12700,12868,lambda s:55+rgu(0,4.5),3.4,3.1,0,1.9); arbu(13180,13250,lambda s:30+rgu(0,4),2.6,4.6,0,1.6); arbu(11310,11990,lambda s:-23.8-rgu(0,.8),1.9,9.,0,1.3); arbu(12410,12760,lambda s:-33-rgu(0,6),2.6,8,0,1.6)
json.dump(AB,open(D_+'arbustes.json','w'))
H.sort(); o={k:[[h,lig(p)] for h,p in v] for k,v in MU.items()}
nz=lambda o: {k:nz(v) for k,v in o.items()} if isinstance(o,dict) else [nz(v) for v in o] if isinstance(o,(list,tuple)) else o if isinstance(o,str) or o is None else (o+0. if o else 0)
open('/home/claude/periph-rush/js/lyon-par-data.js','w').write('// généré par tools/lyon/par : murs, glissières, clôtures (hauteur, [abscisse, latéral, cote]) et haies\nexport const LP_MURS = '+json.dumps(nz(o),separators=(',',':'))+';\nexport const LP_HAIES = '+json.dumps(nz([v for h in H for v in h]),separators=(',',':'))+';\n')
# sorties
SO=[]
for nom,o_,t,za,n,fin,ga,da in SORTIES:
    ga,da=np.array(ga),np.array(da); e=min(ga[-1][0],da[-1][0]); L=[o_-6,o_,o_+t]+[s for s in range(int((o_+t)//10+1)*10,int(n),10)]+[s for s in range(int(n),int(e)+1,3)]; P=[]
    n0=n-(24 if n<11000 else 80)
    for s in L:
        em=1.3+3.5*3; g=float(np.interp(s,[n0,ga[0][0],*ga[1:,0]],[em+.05,*ga[:,1]])); d=float(np.interp(s,*da.T)); P.append([s,round(max(em+.05,g),2),round(max(em+.1,d-.4),2),None if s<n-12 else round(float(alt(s,(np.interp(s,*ga.T)+np.interp(s,*da.T))/2)),2)])
    SO.append(dict(nom=nom,o=o_-6,t=t,n=n0,b=n,fin=fin,w=4,route='la bretelle du périphérique' if n<11000 else 'la contre-allée',P=P))
CEN=[(11002,16),(11200,15.9),(11400,15.7),(11450,15),(11500,14.4)]
def vo(P,pas=6.):
    L=LineString(P); n=int(L.length/pas)+1; o=[]; q=[L.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]; Y=nd.gaussian_filter1d(np.array([y(*a) for a in q]),1.2,mode='nearest'); [o.extend((round(a[0],1),round(a[1],2),round(float(b)+.03,2))) for a,b in zip(q,Y)]; return o
VOI=dict(PA=vo([(11404,30),(11100,28.6)][::-1][:0] or [(11360,26.6),(11700,26.8),(12020,27.4),(12100,27.5),(12245,27.4),(12262,31),(12271,40),(12279,54)]),PB=vo([(12240,-22.8),(12100,-21.4),(12020,-20)][::-1]))
# stationnement
PK=[]
def rang(s0,s1,l,pas,p,ang,dy=0,uti=0):
    for s in np.arange(s0,s1,pas):
        if rg.random()<p: PK.append((round(float(s),1),round(float(l(s) if callable(l) else l),2),round(y(s,l(s) if callable(l) else l)+.04+dy,2),1 if rg.random()<uti else 0,ang))
for a,b in((11230,11318),(11160,11196)): rang(a,b,26,2.6,.86,1.571,0,.12)
rang(11560,12010,32.6,5.8,.72,0,0,.1); rang(11410,11560,24.6,6.2,.3,0); rang(11580,11990,24.4,6.2,.5,0,0,.1); rang(11200,11330,33.8,2.7,.8,1.571); rang(11112,11124,40,2.7,.8,1.571); rang(11172,11192,44,2.7,.85,1.571,0,.2); rang(11172,11192,52,2.7,.85,1.571,0,.2)
rang(10990,11060,31.5,2.7,.7,1.571); rang(11590,11680,37,2.7,.8,1.571); rang(11690,11755,38,2.7,.8,1.571); rang(11775,11850,36.6,2.7,.9,1.571); rang(11775,11850,43,2.7,.8,1.571); rang(11875,11885,42,2.7,.9,1.571); rang(11900,11955,36.6,2.7,.8,1.571); rang(11965,12030,37,2.7,.8,1.571); rang(12014,12040,44,2.7,.85,1.571); rang(12014,12040,50,2.7,.85,1.571)
rang(12350,12372,40,2.7,.7,1.571); rang(12380,12398,48,2.7,.7,1.571); rang(12284,12332,-37.8,2.8,.8,1.571); rang(12880,12930,-42,2.7,.9,1.571); rang(12880,12930,-50,2.7,.9,1.571); rang(12938,12990,-33.8,2.8,.5,1.571); rang(13640,13664,46,2.8,.8,.9)
json.dump(dict(sorties=nz(SO),voies=VOI,parc=nz(PK)),open(D_+'quai_est.json','w')); print({k:len(v) for k,v in o.items()},len(H),[ (q['nom'],q['P'][-1]) for q in SO],len(PK))
