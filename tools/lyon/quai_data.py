from quai_mesh import *
import json
def dens(p,pas=6.):
    L=LineString(p); n=max(2,int(np.ceil(L.length/pas))+1); q=np.array([L.interpolate(t).coords[0] for t in np.linspace(0,L.length,n)]); q[:,1]=nd.gaussian_filter1d(q[:,1],1.2,mode='nearest'); y=alt(q[:,0],np.clip(q[:,1],14,37)); return [round(float(v)+0.,2) for v in np.c_[q,y].ravel()]
VOI=dict(
 A=[(300,17.2),(332,18.9),(350,20),(380,22),(436,24.2),(463,25.2),(500,24.2),(530,22.3),(560,21.3),(1250,21.5),(1545,21.5),(1567,24.3),(1580,25.9),(1673,25.9),(1700,24.7),(1830,24.8),(1850,25.8),(1928,25.8),(1940,27),(1950,32),(1956,40),(1960,72)],
 B=[(1691,72),(1691,33),(1688,27),(1680,23.4),(1665,22.8),(1600,22.4),(1580,21.9),(1565,20.6),(1545,18.2),(1460,18),(1057,18.05),(560,17.9),(546,18.4),(536,20.6),(529,25),(526.5,32),(525.5,40),(525,72)],
 C=[(2546,18.5),(2590,18.9),(2640,18.1),(2745,18),(2780,20.3),(2818,22.4),(2870,25),(2905,26.2),(2935,24.9),(2965,21.4),(2985,19.9),(3010,19.6),(3090,19.4),(3299,20.2)],
 D=[(3299,16.9),(3090,16.1),(3010,16.1),(2985,16.3),(2965,17.6),(2935,21.4),(2905,22.4),(2870,21.2),(2818,18.7),(2780,16.5),(2745,14.7),(2600,15),(2546,15.5)])
rg=np.random.default_rng(5); PK=[]
for a,b in((562,641),(663.5,705),(711,731),(742,769),(826,857),(866,904),(922,952),(961.5,1024)):
    s=a+2.6
    while s<b-2.4:
        if rg.random()<.84: PK.append((s+rg.normal(0,.12),24.0+rg.normal(0,.06),0 if rg.random()<.93 else 1))
        s+=5.75
for s in np.arange(1453,1538,5.9):
    if rg.random()<.7: PK.append((s,24.4+rg.normal(0,.06),0))
PK+=[(428.6,27.0,0),(434.2,27.2,0),(452.6,27.7,0),(1597.6,30.3,0),(1604.4,30.4,1),(1611.0,30.4,0),(1616.8,30.2,0),(1622.8,30.3,0)]
for s in np.arange(2665.5,2752,5.8):
    if rg.random()<.85: PK.append((s,20.05,0))
PK=[(round(float(s),1),round(float(l),2),round(float(alt(s,l)),2),k) for s,l,k in PK]
# haies : [s0,s1,l0,l1,hauteur]
H=[(346,402,11.4,12.6,1.5),(402,475,13.6,14.6,1.5),(505,546,17.5,18.2,.9),(552,757,13.7,15.9,1.25),(768,786,13.7,15.9,1.0),(801,1025,13.7,15.9,1.25),(1054,1397,13.7,15.9,1.3),(1427,1582,13.7,15.9,1.2),(1584,1618,14,16,.6),(1173,1264,35,36.4,1.6),(1451,1552,35,36.4,1.8),(1658,1681,35,36.4,1.7),(1699,1768,34.3,36.4,1.9),(1777,1826,34.6,36.4,1.7),(1865,1903,34.3,36.4,1.6),(2772,2940,-1,-1,.5)]
part,_=pickle.load(open(D_+'quai_part.pkl','rb')); 
for g in polys(part['v']):
    b=g.bounds
    if b[1]>19 and b[3]<34 and b[2]-b[0]>1.5 and b[2]-b[0]<95:   # bacs plantés : bandes suivant la forme
        for s in np.arange(b[0],b[2],12.):
            q=g.intersection(box(s,0,min(s+12,b[2]),60)).buffer(-.28)
            if q.is_empty or q.area<.3: continue
            c=q.bounds; H.append((c[0],c[2],c[1]+.05,c[3]-.05,.62 if b[0]>540 else 1.0))
HA=[]
for s0,s1,l0,l1,h in H:
    if l0<0: G_=np.array(G2); 
    s=np.arange(s0,s1,1.1); 
    larg=1 if l0<0 else max(1,int(np.ceil((l1-l0)/.95)))
    for i,a in enumerate(s):
        for j in range(larg):
            l=(np.interp(a,G_[:,0],G_[:,1])-.7) if l0<0 else l0+(l1-l0)*((j+.5)/larg)
            a_=a+(.5 if j%2 else 0)+rg.normal(0,.12); 
            if a_>s1: continue
            HA.append((round(float(a_),1),round(float(l+rg.normal(0,.08)),2),round(float(alt(a_,max(l,13.)))+.05,2),round(float(h*rg.uniform(.85,1.15)),2)))
HA.sort()
# candélabres : mâts côté quai (double crosse : chaussée et trottoir)
LA=[]
for a,b,l in((345,515,28.9),(556,1050,29.45),(1075,1270,27.2),(1290,1420,25.6),(1450,1545,28.1),(1592,1680,28.2),(1705,1825,28.2),(1850,1930,29),(2030,2125,28.6)):
    for s in np.arange(a+6,b,27.): LA.append((round(float(s),1),l,round(float(alt(s,l))+.12,2)))
for s in np.arange(2600,3290,30.): LA.append((round(float(s),1),round(float(np.interp(s,*np.array(D2).T))+.7,2),round(float(alt(s,22))+.12,2)))
j=dict(voies={k:dens(v) for k,v in VOI.items()},parc=PK,lampes=LA)
nz=lambda o: {k:nz(v) for k,v in o.items()} if isinstance(o,dict) else [nz(v) for v in o] if isinstance(o,(list,tuple)) else (o+0. if o else 0)
open('/home/claude/periph-rush/js/lyon-quai-data.js','w').write('// généré par tools/lyon/quai_data.py : voies du quai (s, latéral, altitude), stationnement, éclairage, haies\nexport const LY_VOIES = '+json.dumps(nz(j['voies']),separators=(',',':'))+';\nexport const LY_PARC = '+json.dumps(nz(PK),separators=(',',':'))+';\nexport const LY_LAMPES = '+json.dumps(nz(LA),separators=(',',':'))+';\nexport const LY_HAIES = '+json.dumps(nz([x for q in HA for x in q]),separators=(',',':'))+';\n')
print(len(PK),len(HA),len(LA),os.path.getsize('/home/claude/periph-rush/js/lyon-quai-data.js'))
