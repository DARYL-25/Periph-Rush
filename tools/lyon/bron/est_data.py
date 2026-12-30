# js/lyon-bron-data.js : murs, glissières, clôtures, haies ; sorties, voies animées et stationnement pour quai_data.py
from quai_mesh import *; import shapely, releve as RV
def ys(s,l):
    X,Z,tx,tz=[v[0] for v in frame(G,np.array([float(s)]))]; r=nd.map_coordinates(SPL,[[((Z+tx*l)-rz)*2],[((X-tz*l)-rx)*2]],order=1,mode='nearest')[0]; return float(r)
Q=DOM.buffer(1.4)
def y(s,l): return float(alt(s,l)) if Q.contains(Point(s,l)) else ys(s,l)
def lig(p,pas=5.,dy=0):
    L=LineString(p); n=max(1,int(np.ceil(L.length/pas))); q=[L.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]; Y=nd.gaussian_filter1d(np.array([y(*a) for a in q]),1,mode='nearest'); return [[round(a[0],1),round(a[1],2),round(float(b)+dy,2)] for a,b in zip(q,Y)]
off=lambda P,d,a=0,b=1e9:[(s,l+d) for s,l in P if a<=s<=b]
im=lambda P,a,b,d=0,pas=12.: [(float(x),float(np.interp(x,*np.array(P).T))+d) for x in np.r_[np.arange(a,b,pas),b]]
def lin(L,H,pas=9.):   # mur de hauteur variable, en tronçons
    o=[]; L=np.array(L,float); hs=np.interp(np.linspace(0,1,64),np.linspace(0,1,len(H)),H)
    n=max(1,int((L[-1,0]-L[0,0])/pas)); t=np.linspace(L[0,0],L[-1,0],n+1)
    for u,(p,q) in enumerate(zip(t[:-1],t[1:])): o.append((round(float(hs[int((u+.5)/n*63)]),2),[(float(p),float(np.interp(p,*L.T))),(float(q),float(np.interp(q,*L.T)))]))
    return o
MU=dict(
 tag=lin([(15096,19.9),(15180,20.1),(15262,19.4)],[4.4,4.6,4.2],24.)+lin([(16503,21.9),(16610,22.0),(16640,22.4),(16924,22.5)],[4.0,3.6,3.6,3.2,2.4],24.)+lin([(17745,-25.2),(17780,-23.5),(17820,-22.6),(17860,-21.6),(17900,-20.9),(17941,-20.5)],[3.6,5.8,6.2,6.2,6.4],20.)+[(1.1,[(16926,22.5),(17060,22.3),(17190,22.3)])],
 gab=[],
 dba=[(.84,[(14134,18.2),(14170,19),(14200,20),(14270,21.5),(14290,21.6)]),(.84,[(14308,20.6),(14326.6,24.9),(14354.5,30.8),(14373,35.3),(14396.5,39.2),(14420,43.6),(14443,46.2)]),(.84,off(G1L,-.9,14384)),(.84,off(D5,.5,15620,15715)),(.84,off(G4,-.85,15712,15930)),(.84,[(17396,17.6),(17428,17.3),(17474,17.4),(17530,15.8)]),(.84,[(14671,53),(14671.6,46.5),(14674.6,36),(14680.4,26.7),(14687.3,19.7),(14693,16.4)]),(.84,[(14682.6,53),(14683.4,44.8),(14687,35.6),(14695.1,27.2),(14705.3,21),(14714.5,18.7),(14719,18.2)])],
 gli=[(.75,off(G1R,.35)),(.75,[(14353,23.4),(14385,28.2),(14408,32.5)]),(.75,off([(14842,49),(14850,43),(14860,37.2),(14867,34.3),(14879,30.8),(14896,27.9),(14919.6,25),(14943,22.4),(14966,19.1),(14976,17.6)],.5)),(.75,im(D3,15320,15522,.4)),(.75,off(G3,-1.4,15430)),(.75,off(D4,.4)),(.75,off(G5,-.3)),(.75,off(D6,.4,16088)),(.75,[(15812,25.9),(15846,25.9),(15890,25.4),(15932,24.9)]),(.75,[(16300,19.3),(16380,18.1),(16440,17.3)]),(.75,[(14160,20.4),(14162,20.4)])],
 clo=[(1.8,[(16928,23),(17060,22.8),(17190,22.8)]),(1.7,[(17404,28.6),(17450,28.4),(17480,26.6),(17530,25.6),(17617,24.6)]),(1.2,[(17240,23),(17252,25.2),(17310,27.4)])])
MU['clo']=[c for c in MU['clo'] if c[1]]
rg=np.random.default_rng(23); H=[]
TS=np.arange(len(T['hS']))
def haie(s0,s1,f,h,pas=.9,j=.35,dy=0,prox=0):
    for s in np.arange(s0,s1,pas):
        l=float(f(s) if callable(f) else f)+rg.normal(0,j); H.append([round(float(s+rg.normal(0,.2)),1),round(l,2),round((y(s,l) if not prox else float(np.interp(s,TS,T['hS'])))-.05+dy,2),round(float(h*rg.uniform(.7,1.3)),2)])
haie(14977,15094,21.0,2.2,.7,.35); haie(14977,15094,21.9,3.4,.9,.3); haie(15265,15420,lambda s:float(np.interp(s,[15265,15317,15420],[20.4,21.6,26.6])),1.1,.9,.6); haie(17404,17640,14.9,.5,1.2,.4); haie(15446,15540,lambda s:float(np.interp(s,[15430,15540],[19.9,24.2])),.3,.45,.7); haie(15640,15690,24.6,.35,.6,.8); haie(15960,15974,28.6,.6,1.,.3); haie(16560,16900,23.8,.8,1.6,.5); haie(17810,17940,20.8,1.6,.8,.7); haie(14900,14942,lambda s:float(np.interp(s,[14900,14942],[28.9,24.6])),.5,1.1,.3)
AB=[]
def arbu(s0,s1,f,h,pas,dy=0,r=1.5):
    for s in np.arange(s0,s1,pas):
        l=float(f(s) if callable(f) else f)+rg.normal(0,.25); q=s+rg.normal(0,.4); X,Z,tx,tz=[v[0] for v in frame(G,np.array([q]))]; AB.append([round(float(q),1),round(float(X-tz*l),1),round(y(q,l)+dy,1),round(float(Z+tx*l),1),round(float(h*rg.uniform(.8,1.25)),1),round(float(r*rg.uniform(.85,1.2)),1),3])
rgu=lambda a,b:rg.uniform(a,b)
rgu=lambda a,b:rg.uniform(a,b)
arbu(15268,15430,lambda s:float(np.interp(s,[15268,15430],[23,29]))+rgu(0,3),4.4,3.0,0,1.9); arbu(17806,17936,lambda s:22.5+rgu(0,5),4.0,2.6,0,2.0); arbu(14980,15090,lambda s:23.6+rgu(0,2),4.6,4.4,0,1.7); arbu(15456,15540,lambda s:float(np.interp(s,[15430,15540],[19.9,24.2])),1.7,5.5,0,1.0); arbu(16526,16600,lambda s:25+rgu(0,6),3.2,4,0,1.8)
json.dump(AB,open(D_+'arbustes.json','w'))
H.sort(); o={k:[[h,lig(p)] for h,p in v] for k,v in MU.items()}
nz=lambda o: {k:nz(v) for k,v in o.items()} if isinstance(o,dict) else [nz(v) for v in o] if isinstance(o,(list,tuple)) else o if isinstance(o,str) or o is None else (o+0. if o else 0)
open('/home/claude/periph-rush/js/lyon-bron-data.js','w').write('// généré par tools/lyon/bron : murs, glissières, clôtures (hauteur, [abscisse, latéral, cote]) et haies\nexport const LB_MURS = '+json.dumps(nz(o),separators=(',',':'))+';\nexport const LB_HAIES = '+json.dumps(nz([v for h in H for v in h]),separators=(',',':'))+';\n')
# chaussée du milieu : [abscisse, rive gauche, rive droite, cote]
open('/home/claude/periph-rush/js/lyon-bron-data.js','a').write('export const LB_MILIEU = '+open(D_+'mid.json').read()+';\n')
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
VOI=dict(PC=vo([(15560,56),(15575,47),(15590,40),(15600,24)][:0] or [(17396,24.8),(17450,24.3),(17530,21.6),(17600,20.4),(17632,18)]))
# stationnement
PK=[]
def rang(s0,s1,l,pas,p,ang,dy=0,uti=0):
    for s in np.arange(s0,s1,pas):
        if rg.random()<p: PK.append((round(float(s),1),round(float(l(s) if callable(l) else l),2),round(y(s,l(s) if callable(l) else l)+.04+dy,2),1 if rg.random()<uti else 0,ang))
rang(17466,17545,31.5,2.7,.75,.9); rang(17548,17600,31.6,2.7,.5,1.571); rang(17404,17440,31.8,5.2,.7,0); rang(17440,17462,38,2.7,.8,1.2); rang(17440,17462,44,2.7,.8,1.2); rang(17296,17316,30,2.6,.0,0); rang(17292,17312,38,5.2,.0,0); rang(16034,16044,36,2.7,.6,0,0,.6); rang(16112,16160,37.5,5.4,.7,0); rang(16000,16008,34,2.8,.6,.3)
for l in np.arange(29.5,60,2.6): PK.append((17313.5,round(float(l),2),round(y(17313.5,float(l))+.04,2),0,0.0)) if rg.random()<.7 else 0
for l in np.arange(34,60,2.6): PK.append((17296.,round(float(l),2),round(y(17296.,float(l))+.04,2),0,0.0)) if rg.random()<.6 else 0
json.dump(dict(sorties=nz(SO),voies=VOI,parc=nz(PK)),open(D_+'quai_est.json','w')); print({k:len(v) for k,v in o.items()},len(H),[ (q['nom'],q['P'][-1]) for q in SO],len(PK))
