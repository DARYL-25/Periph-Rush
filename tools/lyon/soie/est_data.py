# js/lyon-soie-data.js : murs, glissières, clôtures, haies ; sorties, voies animées et stationnement pour quai_data.py
from quai_mesh import *; import shapely, releve as RV
def ys(s,l):
    X,Z,tx,tz=[v[0] for v in frame(G,np.array([float(s)]))]; r=nd.map_coordinates(SPL,[[((Z+tx*l)-rz)*2],[((X-tz*l)-rx)*2]],order=1,mode='nearest')[0]; return float(r)
Q=DOM.buffer(1.4); DV=DOM.buffer(.25); DV2=DOM.buffer(1.7)
import murs_soie as MS
def y(s,l):
    if l<0 and 17900<s<19310: return float(T['hN'][int(s)])-.05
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
MU=dict(tag=tg(MS.WR[1][:6],[4.2,4.2,4.2,4.3,4.4])+tg(MS.WR[1][5:9],[4.4,4.4,4.5,4.6])+tg(MS.WR[1][8:],[4.6,4.8,4.6])+tg([(18950,37.95),(18970,37.6),(19188,37.45)],[4.2,4.2,4.2,4.2,4.2,4.2,3.,1.6,.9])+tg([(p,q-.25) for p,q in MS.WR[3][:9]],[4.2,4.2])+tg([(p,q-.25) for p,q in MS.WR[3][8:]][1:],[4.2,4.2,4.2,3.6])+tg([(19108,15.2),(19184,15.0)],[.7,1.3,2.1,3.,3.9,4.2])+tg(MS.WL[0][4:],[5.6,5.2,5.,4.6,4.4])+tg(MS.WL[1],[3.6,2.2,1.6,2.,2.6])+tg(MS.WL[2],[5.4,4.8,4.4,3.8,3.,2.4,2.2]),gab=[],
 dba=[(.84,[(19352,32.3),(19366,30.9),(19382,29.5),(19440,27.2)]),(.84,[(19411,34),(19439,32.3),(19478,28.4)]),(.84,off(D3,.45,20766,20862)),(.84,dec(G1[3:],-1.2)),(.84,[(18931,33.5),(18950,32.2),(18960,31.8)]),(.84,[(19066,30.9),(19105,30.8)])],
 gli=[(.75,[(18276,41),(18282,34.2),(18291,27.2),(18303.5,23.1),(18320,22.5),(18390,22.5)]),(.75,dec(D1,.4)),(.75,off(D3,.45,20862)),(.75,[(19430,31.8),(19470,29)])],
 clo=[(1.6,[(18210,42),(18222,52)])])
MU['clo']=[c for c in MU['clo'] if c[1]]
rg=np.random.default_rng(23); H=[]
TS=np.arange(len(T['hS']))
def haie(s0,s1,f,h,pas=.9,j=.35,dy=0,prox=0):
    for s in np.arange(s0,s1,pas):
        l=float(f(s) if callable(f) else f)+rg.normal(0,j)
        if DV.contains(Point(s,l)): continue
        H.append([round(float(s+rg.normal(0,.2)),1),round(l,2),round((y(s,l) if not prox else float(np.interp(s,TS,T['hS'])))-.05+dy,2),round(float(h*rg.uniform(.7,1.3)),2)])
brg=lambda s:float(T['BR'][int(s)]); haie(19944,20130,lambda s:brg(s)+1.1,.55,.8,.2); haie(20330,20640,lambda s:brg(s)+1.1,.5,.8,.2); haie(18212,18280,lambda s:19.2,.4,1.4,.4); haie(19362,19436,lambda s:brg(s)+1.6,.45,1.,.4); haie(20990,21000,17.4,.4,1.,.3); haie(18600,18760,lambda s:brg(s)+3.2,1.2,1.1,.5)
AB=[]
def arbu(s0,s1,f,h,pas,dy=0,r=1.5):
    for s in np.arange(s0,s1,pas):
        l=float(f(s) if callable(f) else f)+rg.normal(0,.25); q=s+rg.normal(0,.4)
        if DV2.contains(Point(q,l)): continue
        X,Z,tx,tz=[v[0] for v in frame(G,np.array([q]))]; AB.append([round(float(q),1),round(float(X-tz*l),1),round(y(q,l)+dy,1),round(float(Z+tx*l),1),round(float(h*rg.uniform(.8,1.25)),1),round(float(r*rg.uniform(.85,1.2)),1),3])
rgu=lambda a,b:rg.uniform(a,b)
rgu=lambda a,b:rg.uniform(a,b)
arbu(19480,20760,lambda s:brg(s)+1.9+rgu(0,2.6),2.3,3.7,0,1.9); arbu(18300,18470,lambda s:24.5+rgu(0,7),4.2,2.6,0,1.8); arbu(18215,18275,lambda s:26+rgu(0,10),9,3.,0,1.8); arbu(18590,18750,lambda s:brg(s)+4.5+rgu(0,5),4.,3.6,0,2.); arbu(18886,18930,lambda s:28.4+rgu(0,1),5,2.4,0,1.4); arbu(20780,21000,lambda s:23.8+rgu(0,3),4,2.6,0,1.8)
json.dump(AB,open(D_+'arbustes.json','w'))
H.sort(); o={k:[[h,lig(p)] for h,p in v] for k,v in MU.items()}
nz=lambda o: {k:nz(v) for k,v in o.items()} if isinstance(o,dict) else [nz(v) for v in o] if isinstance(o,(list,tuple)) else o if isinstance(o,str) or o is None else (o+0. if o else 0)
open('/home/claude/periph-rush/js/lyon-soie-data.js','w').write('// généré par tools/lyon/soie : murs, glissières, clôtures (hauteur, [abscisse, latéral, cote]) et haies\nexport const LC_MURS = '+json.dumps(nz(o),separators=(',',':'))+';\nexport const LC_HAIES = '+json.dumps(nz([v for h in H for v in h]),separators=(',',':'))+';\n')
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
rang(18679,18684,0,9,0,0)
for l in np.arange(27,38,2.7): [PK.append((q_,round(float(l),2),round(y(q_,float(l))+.04,2),0,0.)) for q_ in(18681.5,18692.) if rg.random()<.75]
json.dump(dict(sorties=nz(SO),voies=VOI,parc=nz(PK)),open(D_+'quai_est.json','w')); print({k:len(v) for k,v in o.items()},len(H),[ (q['nom'],q['P'][-1]) for q in SO],len(PK))
