# js/lyon-est-data.js : murs, glissières, clôtures, haies ; sorties, voies animées et stationnement pour quai_data.py
from quai_mesh import *; import shapely, releve as RV
def ys(s,l):
    X,Z,tx,tz=[v[0] for v in frame(G,np.array([float(s)]))]; r=nd.map_coordinates(SPL,[[((Z+tx*l)-rz)*2],[((X-tz*l)-rx)*2]],order=1,mode='nearest')[0]; return float(r)
Q=DOM.buffer(1.4)
def y(s,l): return float(alt(s,l)) if Q.contains(Point(s,l)) else ys(s,l)
def lig(p,pas=5.,dy=0):
    L=LineString(p); n=max(1,int(np.ceil(L.length/pas))); q=[L.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]; Y=nd.gaussian_filter1d(np.array([y(*a) for a in q]),1,mode='nearest'); return [[round(a[0],1),round(a[1],2),round(float(b)+dy,2)] for a,b in zip(q,Y)]
off=lambda P,d:[(s,l+d) for s,l in P]
MU=dict(
 tag=[(6.1,[(7503,10.5),(7530,10.4),(7557,10.3)]),(3.4,[(7496,11.2),(7503,10.6)]),(2.6,[(7880,16.6),(7900,17.2),(7926,19.8),(7980,22),(8023,24.1)]),(2.1,[(8024,22),(8060,24.3),(8092,27.2)]),(2.2,[(8146,29.8),(8180,31.8),(8213,34.4)]),(2.0,[(8693,27.9),(8740,27),(8786,25.6)]),(2.2,[(8938,15.9),(8960,15.5),(9060,15.3),(9185,15.3)]),(3.35,[(9186,15.3),(9269,15.3)]),(2.1,[(9270,15.4),(9312,15.6),(9340,18)]),(1.7,[(9608,15.5),(9652,15.4)])],
 gab=[],
 dba=[(.84,[(8344,15),(8365,17),(8400,18.1),(8430,18.9),(8446,19.2)]),(.84,[(7724,20.0),(7740,14.4),(7750,10.6),(7755,9.9)]),(.84,[(7721,30),(7730,26.4),(7740,22.6),(7750,18.2),(7760,14.7),(7768,13.6)]),
      (.84,[(7728,-10.7),(7740,-10.3),(7770,-9.2),(7800,-7.6),(7830,-3.9),(7850,-2.2),(7870,-.6),(7884,-.1)]),(.84,[(7740,-18.9),(7780,-17.4),(7830,-11.3),(7860,-8.5),(7885,-5.6),(7891,-5)]),
      (.84,[(7372,-16.5),(7380,-10),(7390,-4.8),(7405,-2.6)]),(.84,[(7552,-.5),(7565,-1.8),(7585,-4.9),(7600,-8.4),(7620,-13),(7640,-18.2)]),(.84,[(10060,-19),(10070,-14),(10080,-8.8),(10090,-4.8),(10100,-2)]),(.84,[(10078,-17.6),(10100,-11.6),(10140,-11.4),(10158,-11.5)]),(.84,[(10166,37.4),(10180,31.8),(10190,28.5),(10200,25.7),(10210,23.4),(10220,21.6),(10230,20),(10242,18.4)])],
 gli=[(.75,off(D2[8:],.5)),(.75,[(8486,18),(8490,18.4),(8500,20.7),(8510,23.5),(8520,26.9),(8530,30.7),(8540,35.5),(8550,40.7),(8560,45.7)]),(.75,off(D3[3:],.5)),(.75,[(9470,20.4),(9480,24.8),(9490,29.9),(9500,36),(9510,42),(9520,48.2),(9530,54.4)]),
      (.75,off(D1[:8],.5)),(.75,[(8777,47),(8778,41.4),(8780.4,36),(8789,25.6),(8800,19.1),(8809,14.8)]),(.75,[(8786,48),(8787.6,41),(8791,35.6),(8800,28.2),(8810,23.6),(8820,20.4),(8830,19),(8838,18.2)]),(.75,[(9601,49.2),(9610,43.4),(9620,37.1),(9630,30.8),(9640,24.8),(9650,19.3),(9660,15)]),(.75,[(9614,50.8),(9630,39.8),(9640,33.4),(9650,28.4),(9660,24.1),(9670,21),(9683,18.8)]),(.75,[(10142,39.4),(10150,34),(10160,28),(10170,23.4),(10180,19.4),(10190,16.7),(10200,14.2),(10209,11.9)]),(.7,[(8228,19),(8300,19.3),(8400,19.9)])],
 clo=[(1.7,[(7766,15),(7830,16.4),(7874,16.6)]),(1.5,[(8096,17.5),(8150,17.3),(8226,17.4)]),(1.8,[(7900,34),(7902,17.4)][:0] or [(8860,24),(8900,22.4),(8934,17.4)]),(2.0,[(9346,18.2),(9380,19.6),(9420,20.4),(9450,23),(9470,30.4),(9490,41.6),(9508,51.4)]),(1.6,[(10470,31),(10471,60)]),(1.6,[(10543,31),(10543,60)])])
MU['clo']=[c for c in MU['clo'] if c[1]]
rg=np.random.default_rng(23); H=[]
TS=np.arange(len(T['hS']))
def haie(s0,s1,f,h,pas=.9,j=.35,dy=0,prox=0):
    for s in np.arange(s0,s1,pas):
        l=float(f(s) if callable(f) else f)+rg.normal(0,j); H.append([round(float(s+rg.normal(0,.2)),1),round(l,2),round((y(s,l) if not prox else float(np.interp(s,TS,T['hS'])))-.05+dy,2),round(float(h*rg.uniform(.7,1.3)),2)])
haie(8940,9186,15.0,.42,1.1,.1,.3); haie(9186,9268,15.0,.45,1.3,.1,.1); haie(9270,9318,15.1,.5,1.1,.1,.3); haie(8944,9004,15.55,.75,.5,.12,1.7)
AB=[]
def arbu(s0,s1,f,h,pas,dy=0,r=1.5):
    for s in np.arange(s0,s1,pas):
        l=float(f(s) if callable(f) else f)+rg.normal(0,.25); q=s+rg.normal(0,.4); X,Z,tx,tz=[v[0] for v in frame(G,np.array([q]))]; AB.append([round(float(q),1),round(float(X-tz*l),1),round(y(q,l)+dy,1),round(float(Z+tx*l),1),round(float(h*rg.uniform(.8,1.25)),1),round(float(r*rg.uniform(.85,1.2)),1),3])
arbu(8990,9034,16.6,2.6,1.7,1.0,1.2); arbu(9140,9182,16.6,2.7,1.7,1.0,1.2); arbu(8860,8936,lambda s:float(np.interp(s,[8860,8900,8936],[24.8,23.2,18.8])),1.8,2.6); arbu(9344,9470,lambda s:float(np.interp(s,[9344,9380,9420,9450,9470],[19.6,21,21.8,24.8,32.6])),3.6,2.1,0,1.7)
arbu(9590,9660,lambda s:-20-rg.uniform(0,2),3.4,2.3,0,1.8); arbu(8010,8290,lambda s:-17.4-rg.uniform(0,2),2.8,2.6,0,1.7); arbu(8300,8400,lambda s:-21-rg.uniform(0,2),2.8,2.8,0,1.7); arbu(10550,10640,lambda s:21+rg.uniform(0,2),2.2,3.2,0,1.5); arbu(8260,8304,18.7,1.7,2.4,0,1.2)
json.dump(AB,open(D_+'arbustes.json','w'))
H.sort(); o={k:[[h,lig(p)] for h,p in v] for k,v in MU.items()}
nz=lambda o: {k:nz(v) for k,v in o.items()} if isinstance(o,dict) else [nz(v) for v in o] if isinstance(o,(list,tuple)) else o if isinstance(o,str) or o is None else (o+0. if o else 0)
open('/home/claude/periph-rush/js/lyon-est-data.js','w').write('// généré par tools/lyon/est : murs, glissières, clôtures (hauteur, [abscisse, latéral, cote]) et haies\nexport const LE_MURS = '+json.dumps(nz(o),separators=(',',':'))+';\nexport const LE_HAIES = '+json.dumps(nz([v for h in H for v in h]),separators=(',',':'))+';\n')
# sorties
SO=[]
for nom,o_,t,za,n,fin,ga,da in SORTIES:
    ga,da=np.array(ga),np.array(da); e=min(ga[-1][0],da[-1][0]); L=[o_,o_+t]+[s for s in range(int((o_+t)//10+1)*10,int(n),10)]+[s for s in range(int(n),int(e)+1,3)]; P=[]
    n0=n-(12 if n<8000 else 45)
    for s in L:
        em=1.3+3.5*(2 if s<7768 else 3); g=float(np.interp(s,[n0,ga[0][0],*ga[1:,0]],[em+.05,*ga[:,1]])); d=float(np.interp(s,*da.T)); P.append([s,round(max(em+.05,g),2),round(max(em+.1,d-.4) if s>o_ else em+.1,2),None if s<n-12 else round(float(alt(s,(np.interp(s,*ga.T)+np.interp(s,*da.T))/2)),2)])
    SO.append(dict(nom=nom,o=o_,t=t,n=n0,b=n,fin=fin,w=4,route='la bretelle du périphérique' if n<7800 else 'la D383',P=P))
# voie animée : D383 → A7 nord (viaduc puis boucle)
def wsl(P):
    o=[]
    for x,z in P:
        k=np.arange(7560,7900); d=np.hypot(G[1][k]-x,G[2][k]-z); i=k[d.argmin()]; X,Z,tx,tz=[float(v[0]) for v in frame(G,np.array([float(i)]))]; dx,dz=x-X,z-Z; o.append((i+dx*tx+dz*tz,-dx*tz+dz*tx))
    return o
CP=json.load(open(D_+'cotes_ponts.json'))['V1']
W=[(1822.5,4505),(1820.5,4540),(1818.2,4575),(1817,4600),(1817.3,4640),(1819.6,4670),(1822.8,4700),(1826.6,4722),(1826,4738),(1820,4752),(1808,4761.5),(1794,4764.5),(1779,4761.5),(1766,4754)]
from scipy.interpolate import splprep,splev
tck,_=splprep(np.array(W).T,s=0,k=3); w=np.array(splev(np.linspace(0,1,60),tck)).T; V=[]
for x,z in w:
    hh=float(np.interp(z,[4575,4690],[CP[-1],CP[0]])) if 4573<z<4692 and x<1824 else float(val(SPL,np.array([x]),np.array([z]))[0]); V.append(hh)
V=nd.gaussian_filter1d(nd.median_filter(np.array(V),3,mode='nearest'),1.5,mode='nearest'); sL=wsl(w); voie=[round(float(v),2) for (s,l),h in zip(sL,V) for v in(s,l,h+.03)]
# stationnement
PK=[]
def rang(s0,s1,l,pas,p,ang,dy=0,uti=0):
    for s in np.arange(s0,s1,pas):
        if rg.random()<p: PK.append((round(float(s),1),round(float(l(s) if callable(l) else l),2),round(y(s,l(s) if callable(l) else l)+.04+dy,2),1 if rg.random()<uti else 0,ang))
rang(7776,7852,20.4,2.6,.62,1.571,0,.05); rang(8363,8399,42.4,2.7,.7,1.571); rang(8228,8262,50,6,.6,.7); rang(8822,8856,lambda s:float(np.interp(s,[8822,8856],[44,29])),5.4,.6,1.2)
rang(10548,10602,31.6,5.6,.8,0); rang(10554,10592,38.4,2.8,.6,1.571); rang(10610,10660,31.6,5.6,.7,0); rang(10664,10700,41,2.9,.5,1.1)
yD=ys(10388,41.5)+5.15
for s in np.arange(10394,10462,2.9):
    if rg.random()<.8: PK.append((round(float(s),1),44.6,round(yD,2),0,1.571))
json.dump(dict(sorties=nz(SO),voies=dict(EA=voie),parc=nz(PK)),open(D_+'quai_est.json','w')); print({k:len(v) for k,v in o.items()},len(H),[ (q['nom'],q['P'][-1]) for q in SO],len(PK),voie[:6],voie[-6:])
