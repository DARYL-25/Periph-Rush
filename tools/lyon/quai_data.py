from quai_mesh import *
import json
_ys=np.load('/home/claude/lyon2/alt_sud.npz')['y']; alt_n=alt
def alt(s,l):
    s,l=np.broadcast_arrays(np.asarray(s,float),np.asarray(l,float)); a=np.asarray(alt_n(np.clip(s,320,3299),np.clip(l,10,37.9))); b=nd.map_coordinates(_ys,[(np.clip(s,3291,6459)-3290).ravel(),((l-10)/.5).ravel()],order=1,mode='nearest').reshape(s.shape)+.03; r=np.where(s>3296,b,a); return r if r.ndim else float(r)
def dens(p,pas=6.):
    L=LineString(p); n=max(2,int(np.ceil(L.length/pas))+1); q=np.array([L.interpolate(t).coords[0] for t in np.linspace(0,L.length,n)]); q[:,1]=nd.gaussian_filter1d(q[:,1],1.2,mode='nearest'); y=alt(q[:,0],np.where(q[:,0]>3296,q[:,1],np.clip(q[:,1],14,37))); return [round(float(v)+0.,2) for v in np.c_[q,y].ravel()]
VOI=dict(
 A=[(300,17.2),(332,18.9),(350,20),(380,22),(436,24.2),(463,25.2),(500,24.2),(530,22.3),(560,21.3),(1250,21.5),(1545,21.5),(1567,24.3),(1580,25.9),(1673,25.9),(1700,24.7),(1830,24.8),(1850,25.8),(1928,25.8),(1940,27),(1950,32),(1956,40),(1960,72)],
 B=[(1691,72),(1691,33),(1688,27),(1680,23.4),(1665,22.8),(1600,22.4),(1580,21.9),(1565,20.6),(1545,18.2),(1460,18),(1057,18.05),(560,17.9),(546,18.4),(536,20.6),(529,25),(526.5,32),(525.5,40),(525,72)],
 C=[(2420,60),(2432,42),(2441,33),(2450,30.2),(2465,28.6),(2485,28.4),(2503,29.2),(2516,28.8),(2530,24),(2546,18.6),(2590,18.9),(2640,18.1),(2745,18),(2780,20.3),(2818,22.4),(2870,25),(2905,26.2),(2935,24.9),(2965,21.4),(2985,19.9),(3010,19.6),(3090,19.4),(3160,20.6),(3240,21.9),(3560,22.1),(3590,23.5),(3604,25.6),(3613,29.5),(3620,33.6),(3634,41.6),(3650,51),(3664,60)],
 D=[(3662,56),(3646,45.4),(3632,37),(3622,31),(3613,26),(3603,22.3),(3585,20.1),(3560,19),(3240,18.9),(3160,17.2),(3090,16.1),(3010,16.1),(2985,16.3),(2965,17.6),(2935,21.4),(2905,22.4),(2870,21.2),(2818,18.7),(2780,16.5),(2745,14.7),(2600,15),(2556,15.8),(2540,22.5),(2524,30.4),(2505,31.8),(2482,31.2),(2464,31.8),(2449,33.6),(2437,44),(2424,62)])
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
COUR=json.load(open('/home/claude/lyon2/cours.json'))
for q,h in COUR.items(): s_,l_,k_,a_=q.split(':'); PK.append((float(s_),float(l_),round(h,2),int(k_),float(a_)))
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
    if s1>2396 and s0<2586: h=.7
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
for a,b,l in((345,515,28.9),(556,1050,29.45),(1075,1270,27.2),(1290,1420,25.6),(1450,1545,28.1),(1592,1680,28.2),(1705,1825,28.2),(1850,1930,29),(2030,2125,28.6),(2440,2495,21.6)):
    for s in np.arange(a+6,b,27.): LA.append((round(float(s),1),l,round(float(alt(s,l))+.12,2)))
for s in np.arange(2600,3290,30.): LA.append((round(float(s),1),round(float(np.interp(s,*np.array(D2).T))+(.7 if s<3150 else 3.2),2),round(float(alt(s,22))+.12,2)))
for s,l in((3310.8,26.9),(3346.6,26.9),(3383.6,26.9),(3418.6,26.9),(3454.4,26.9),(3490.4,26.9),(3526.6,26.9),(3561.4,26.9),(3594,26.6),(3634,29.2),(3669,33.2),(3703,37)): LA.append((s,l,round(float(alt(s,l))+.12,2)))
# sorties : [abscisse, bord gauche, bord droit, cote] ; cote nulle : celle de la M7
EA=[[1625,11.6,12.0,None],[1640,11.6,13.7,None],[1660,11.6,15.0,None],[1684,11.6,16.5,None],[1700,11.6,17.2,None]]+[[s,float(np.interp(s,[1700,1745,1757,1772,1845,1935,2120],[11.7,13.2,13.8,14.2,14.5,14.6,14.7])),float(np.interp(s,[1700,1740,1757,1850,1880,2010,2120],[17.2,18.8,19.3,20.1,20.6,19.6,19.4])),round(float(alt(s,16)),2)] for s in range(1710,2121,10)]
EB=[[2394,11.8,15.2,None],[2405,12.2,16.0,round(float(alt(2405,14)),2)]]+[[s,float(np.interp(s,[2405,2420,2440,2500,2560],[12.2,13.9,14.4,14.3,16.5])),float(np.interp(s,[2405,2420,2440,2500,2530,2560],[16,20.6,20.4,19.4,20.5,23])),round(float(alt(s,16)),2)] for s in range(2410,2561,10)]
SO=[dict(nom='1.3 Gerland, La Confluence',o=1625,t=25,n=1702,b=1757,fin=1848,w=5,P=EA),dict(nom='2 Oullins-Centre, La Mulatière',o=2392,t=1.5,n=2395,b=2426,fin=2496,w=3.4,P=EB)]
from sorties_sud import sorties; SO+=sorties(alt)
QE=json.load(open('/home/claude/lyon3/quai_est.json')); SO+=QE['sorties']; PK+=[tuple(p) for p in QE['parc']]
QP=json.load(open('/home/claude/lyon4/quai_est.json')); SO+=QP['sorties']; PK+=[tuple(p) for p in QP['parc']]; 
QB=json.load(open('/home/claude/lyon5/quai_est.json')); SO+=QB['sorties']; PK+=[tuple(p) for p in QB['parc']]; PK.sort(key=lambda p:p[0])
j=dict(voies=dict({k:dens(v) for k,v in VOI.items()},**QE['voies'],**QP['voies'],**QB['voies']),parc=PK,lampes=LA)
nz=lambda o: {k:nz(v) for k,v in o.items()} if isinstance(o,dict) else [nz(v) for v in o] if isinstance(o,(list,tuple)) else (o+0. if o else 0)
open('/home/claude/periph-rush/js/lyon-quai-data.js','w').write('// généré par tools/lyon/quai_data.py : voies du quai (s, latéral, altitude), stationnement, éclairage, haies\nexport const LY_VOIES = '+json.dumps(nz(j['voies']),separators=(',',':'))+';\nexport const LY_SORTIES = '+json.dumps([dict(q,P=[[p[0],round(p[1],2),round(p[2],2),p[3]] for p in q['P']]) for q in SO],separators=(',',':'),ensure_ascii=False)+';\nexport const LY_PARC = '+json.dumps(nz(PK),separators=(',',':'))+';\nexport const LY_LAMPES = '+json.dumps(nz(LA),separators=(',',':'))+';\nexport const LY_HAIES = '+json.dumps(nz([x for q in HA for x in q]),separators=(',',':'))+';\n')
print(len(PK),len(HA),len(LA),os.path.getsize('/home/claude/periph-rush/js/lyon-quai-data.js'))
