# Gerland → Moulin à Vent → États-Unis → Grand Parilly → parc de Parilly : bâtiments sur leur emprise réelle (BD TOPO), hauteurs LiDAR
# volumes et couleurs relevés sur photos (Panoramax / IGN, Licence Ouverte, juin 2022 et août 2026) ; enseignes réduites à leurs aplats de couleur, sans texte ni logo
from prim_est import *
import imm_sud as IS
from shapely.geometry import Point,Polygon as Pg
NOIR=(38,40,44);ANT=(62,66,72);BLC=(228,229,226);GRI=(186,190,192);MAR=(18,58,140);JAU=(250,206,20)
def Hb(o,pc=50):
    p=Pg(o['c']).buffer(-1.5); p=p if not p.is_empty else Pg(o['c']); b=p.bounds; g=np.array([(x,z) for x in np.arange(b[0],b[2],1.5) for z in np.arange(b[1],b[3],1.5) if p.contains(Point(x,z))] or [p.centroid.coords[0]]); h=val(HAUTR,g[:,0],g[:,1]); h=h[h>-50]; return float(np.percentile(h,pc)-np.median(val(SPL,g[:,0],g[:,1]))) if len(h) else 6.
# ---- façades
def lettres(S,a,b,u,v,d,c,n=6,seed=1): pass
def aplat(S,a,b,u,v,c,d=.28,liser=None,f='peint'):
    "panneau d'enseigne : caisson uni, dans la couleur réelle, sans texte"
    S.box(a,b,u,v,.02,d,c,f)
    if liser: S.box(a,b,u,u+.16,d,d+.03,liser,'peint',cot=0,bas=0,haut=0)
def pans(S,L,H,st):
    for (a,b,u,v,c,*r) in st.get('pan',{}).get(face_nom(S,L,st),[]):
        a=a if a>=0 else L+a; b=b if b>0 else L+b; aplat(S,min(a,b),min(L,max(a,b)),u if u>=0 else H+u,v if v>0 else H+v,c,*(r or ()))
def face_nom(S,L,st): return 'route' if S.v>.6 else 'dos' if S.v<-.6 else 'amont' if S.lon<0 else 'aval'
def tole(S,L,H,st):
    "grand magasin : bardage clair à panneaux de teintes voisines, fentes vitrées verticales"
    m=st['mur']; R=S.R; n=max(1,round(L/st.get('tr',6.))); w=L/n; hs=st.get('hs',2.4); S.mur(0,L,-1.5,hs,[],sh(m,.72),'beton')
    for i in range(n):
        for (u,v) in ((hs,hs+(H-hs)*.42),(hs+(H-hs)*.42,H)): S.q(i*w,(i+1)*w,u,v,0,sh(m,R.choice((.94,.98,1.,1.03))),'nervure')
        if S.v>-.6 and L>12:
            for _ in range(R.choice((0,1,1,2))): x=i*w+R.uniform(.6,w-1.4); u=hs+R.choice((.6,.6,(H-hs)*.45)); S.q(x,x+.75,u,u+R.uniform(2.2,3.6),.03,R.choice(((70,86,98),(206,214,216),(120,136,146))),'verre',.31)
    S.box(0,L,H-.2,H+.12,0,.1,sh(m,.8),'metal',cot=0); pans(S,L,H,st)
def garage(S,L,H,st):
    "concession : rez-de-chaussée vitré toute hauteur, bandeau plein en tête, portiques clairs"
    m=st['mur']; tt=min(st.get('tt',1.9),H*.4); vis=S.v>-.4 and L>5; base=st.get('bas',sh(m,1.2))
    if not vis: S.mur(0,L,-1.5,H,[],m,'nervure'); S.box(0,L,H-.2,H+.12,0,.1,sh(m,.8),'metal',cot=0); pans(S,L,H,st); return
    S.mur(0,L,-1.5,.45,[],base,'beton'); n=max(1,round(L/st.get('w',3.0))); w=L/n; e=H-tt-.45; k=max(1,round(e/2.8))
    for i in range(n):
        for j in range(k): S.q(i*w,(i+1)*w,.45+j*e/k,.45+(j+1)*e/k,-.12,S.R.choice(((44,54,62),(50,60,68),(40,48,56))),'verre',.31)
    for i in range(n+1): x=min(L-.05,max(.05,i*w)); S.box(x-.05,x+.05,.45,H-tt,-.12,.05,st.get('men',(70,72,76)),'metal',bas=0,haut=0)
    for j in range(1,k): S.box(0,L,.45+j*e/k-.05,.45+j*e/k+.05,-.12,.04,st.get('men',(70,72,76)),'metal',cot=0)
    S.box(0,L,H-tt,H+.25,-.15,.25,m,'metal')
    for a,b,c in st.get('port',()):   # portiques d'entrée
        if S.v>.6: a_,b_=a*L,b*L; S.box(a_,b_,H-tt-.3,H+.55,.25,.7,c,'metal'); [S.box(x,x+.7,-.5,H-tt-.3,.25,.7,c,'metal',bas=0) for x in(a_,b_-.7)]
    pans(S,L,H,st)
def etages(S,L,H,st):
    "bureaux vitrés sur plusieurs niveaux, bandeaux sombres"
    m=st['mur']; n=max(1,round(H/st.get('et',3.5))); e=H/n; nb=max(1,round(L/st.get('w',2.7))); w=L/nb
    for j in range(n):
        u=j*e; S.box(0,L,(u if j else -1.5),u+.95,-.1,.06,m,'metal',cot=0)
        for i in range(nb): S.q(i*w,(i+1)*w,u+.95,u+e,-.1,S.R.choice(st.get('v',((56,70,82),(48,60,72),(64,80,92)))),'verre',.31)
        for i in range(nb+1): x=min(L-.04,max(.04,i*w)); S.box(x-.04,x+.04,u+.95,u+e,-.1,.05,st.get('men',(96,100,104)),'metal',bas=0,haut=0)
    S.box(0,L,H-.1,H+.5,-.1,.12,m,'metal'); pans(S,L,H,st)
def barre(S,L,H,st):
    "immeuble d'habitation : trame régulière de fenêtres, loggias et stores"
    m=st['mur']; et=st.get('et',2.85); n=max(1,int((H-1.2)/et)); pas=st.get('pas',3.1); C=IS.baies(L,pas,1.0) if L>5 else []; T=[]
    if S.v<-.7 and st.get('fond',1): C=C[::2]
    for j in range(n):
        for i,c in enumerate(C): w=st.get('w',1.35) if i%3 else st.get('w2',.8); T.append((c-w/2,c+w/2,1.25+j*et,1.25+j*et+1.35))
    S.mur(0,L,-1.5,H,T,lambda y:st.get('soc',sh(m,.8)) if y<.9 else m,'enduit')
    for t in T:
        S.tableau(*t,.16,m); S.vitre(*t,-.16)
        if S.R.random()<.45: S.q(t[0],t[1],t[3]-(t[3]-t[2])*S.R.uniform(.25,1),t[3],-.12,S.R.choice(((224,222,214),(206,200,188),(190,196,198))),'persienne')
        S.box(t[0]-.05,t[1]+.05,t[2]-.08,t[2],0,.07,sh(m,.9),'pierre')
    for x,w,c in st.get('bandes',()):
        if L>9: S.box(x*L-w/2,x*L+w/2,0,H,0,.05,c,'enduit',bas=0,haut=0)
    if st.get('couleurs') and S.v>-.6:
        for t in T:
            if S.R.random()<.34: S.q(t[1]+.02,min(L,t[1]+.7),t[2]-.5,t[3]+.4,.03,S.R.choice(st['couleurs']),'peint')
    S.box(0,L,H-.25,H+.3,0,.18,sh(m,.92),'beton',cot=0); pans(S,L,H,st)
def pignons(S):
    "pôle moto : file de pignons anthracite et de volumes blancs vitrés, en retrait de la contre-allée"
    s=11417.; l0,l1=47.,76.; m=(66,70,76)
    pat=[3,0,3,0,2,0,3,0,2,0]; u=8.35; y=[ysl(s_,l) for s_ in range(11417,11568,15) for l in(50,72)]; g=float(np.percentile(y,40)); R=S.R=random.Random(7); E=[]
    for k in pat:
        n=k or 1; L=n*u; P=[Wsl(*p) for p in((s,l0+(0 if k else .9)),(s+L,l0+(0 if k else .9)),(s+L,l1),(s,l1))]; S.g=g; E.append((np.array(P),g,10))
        if k:
            for i in range(n):
                p0,p1,q1,q0=[Wsl(*p) for p in((s+i*u,l0),(s+(i+1)*u,l0),(s+(i+1)*u,l1),(s+i*u,l1))]; eg,ap=7.0,9.5
                for a,b in((p0,p1),(q0,q1)):
                    S.g=g; seg(S,a,b); 
                    if (Wsl(s+u,l0-9)-a)@S.seg[2]<0 and a is p0: S.seg=(S.seg[0],S.seg[1],-S.seg[2])
                    if a is q0 and (Wsl(s+u,l1+9)-a)@S.seg[2]<0: S.seg=(S.seg[0],S.seg[1],-S.seg[2])
                    T=[(1.4,u-1.4,4.3,6.7),(1.2,u-1.2,.3,3.5)] if a is p0 else []
                    S.mur(0,u,-1.5,eg,T,m,'nervure'); S.poly([(0,eg,0),(u,eg,0),(u/2,ap,0)],(0,0,1),m,'nervure')
                    for t in T: S.tableau(*t,.25,sh(m,.7),'metal'); S.vitre(*t,-.25,'verre',(52,66,80)); [S.box(x-.05,x+.05,t[2],t[3],-.25,-.1,(44,46,50),'metal',bas=0,haut=0) for x in np.linspace(t[0],t[1],4)[1:-1]]
                    if a is p0: S.box(0,.22,-1,eg,0,.14,sh(m,.75),'metal'); aplat(S,u*.3,u*.7,7.15,7.75,R.choice(((206,208,208),(196,40,40),(206,208,208),(60,120,60),(230,120,30),(206,208,208),(40,90,170))),.12)
                    S.seg=None
                mid=lambda a,b:(a+b)/2; k0,k1=mid(p0,p1),mid(q0,q1); S.g=g
                monde(S,[pt3(p0,g+7),pt3(q0,g+7),pt3(k1,g+9.5),pt3(k0,g+9.5)],(92,96,102),'nervure',(0,1,0)) if 0 else None
                for a,b in((p0,q0),(p1,q1)): S.g=0; face(S,[pt3(a,g+7),pt3(b,g+7),pt3(k1,g+9.5),pt3(k0,g+9.5)],(96,100,106),'nervure',(0,1,0))
        else:
            o=dict(c=[tuple(p) for p in P],s=[s,s+L]); batir2(S,o,dict(fac=etages,mur=BLC,et=3.6,w=2.1,toit='plat',ctoit=(196,198,198),men=(210,212,212)),7.0,1,g)
        s+=L
    S.g=0
    for sx,sg_ in((11417,-1),(11417+sum((k or 1) for k in pat)*u,1)):
        a,b=Wsl(sx,l0),Wsl(sx,l1); S.g=g; L=seg(S,a,b); 
        if (Wsl(sx+sg_*5,l0)-a)@S.seg[2]<0: S.seg=(S.seg[0],S.seg[1],-S.seg[2])
        S.mur(0,L,-1.5,7.,[],m,'nervure'); S.seg=None
    return E
def batir2(S,o,st,H,cote=1,g=None):
    "comme batir, mais les deux côtés de la route sont regardés depuis la route"
    P=np.array(Pg(o['c']).simplify(.25).exterior.coords)[:-1]; pg=Pg(P)
    if pg.exterior.is_ccw: P=P[::-1]
    S.R=random.Random(int(o['s'][0]*7)); q=pg.buffer(2.0).exterior; y=[float(val(SPL,np.array([c[0]]),np.array([c[1]]))[0]) for c in [q.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,24)]]; S.g=float(np.percentile(y,30)) if g is None else g; sm=float(np.mean(o['s'])); X,Z,tx,tz=[v[0] for v in frame(G,np.array([sm]))]; dr=np.array([-tz,tx])*cote; g0=S.g
    for a,b in zip(P,np.roll(P,-1,0)):
        if np.hypot(*(b-a))<.4: continue
        S.g=g0; L=seg(S,a,b); m=(a+b)/2+S.seg[2]*.5
        if pg.contains(Point(*m)): S.seg=(S.seg[0],S.seg[1],-S.seg[2])
        S.v=-float(S.seg[2]@dr); S.lon=float(S.seg[2]@np.array([tx,tz])); S.sens=float(S.seg[1]@np.array([tx,tz])); st['fac'](S,L,H,st)
        if st.get('toit') in('tuile','fibro','zinc'): S.box(-.2,L+.2,H-.3,H,0,.45,st.get('corn',(214,206,192)),'pierre',cot=0)
    S.seg=None; S.g=g0; toits(S,P,H,dict(st,dep=st.get('dep',min(4.5,np.sqrt(pg.area)*.28)),ht=st.get('ht',1.9)))
    if st.get('tech'): 
        c=pg.representative_point(); 
        for i in range(st['tech']): x,z=c.x+S.R.uniform(-6,6),c.y+S.R.uniform(-5,5); S.seg=(np.array([x,z]),np.array([tx,tz]),np.array([tz,-tx])); S.box(-1.6,1.6,H-.4,H+1.5,-1.2,1.2,(168,170,170),'metal'); S.seg=None
    return P,g0,H
def panneau_route(S,s0,s1,l,g,u,v,c,ep=.3,bord=None,cote=1):
    "grand aplat de couleur posé sur une façade parallèle à la route, donné en abscisses"
    a,b=Wsl(s0,l),Wsl(s1,l); S.g=g; L=seg(S,a,b); 
    if (Wsl(s0,l-cote*9)-a)@S.seg[2]<0: S.seg=(S.seg[0],S.seg[1],-S.seg[2])
    S.box(0,L,u,v,-.3,ep,c,'peint')
    if bord: [S.box(*q,ep,ep+.03,bord,'peint') for q in((0,L,u,u+.25),(0,L,v-.25,v),(0,.25,u,v),(L-.25,L,u,v))]
    S.seg=None
def totem(S,s,l,h,w,L,ep=.55,a=0):
    "totem : bandes de couleur empilées [(hauteur relative, couleur)]"
    rep(S,s,l,a); y=0
    for k,c in L: S.box(-ep/2,ep/2,y,y+h*k,-w/2,w/2,c,'peint'); S.poly([(-ep/2,y,-w/2),(ep/2,y,-w/2),(ep/2,y+h*k,-w/2),(-ep/2,y+h*k,-w/2)],(0,0,-1),c,'peint'); y+=h*k
    S.seg=None
def drapeau(S,s,l,h,c): rep(S,s,l,.3); S.cyl(0,-.3,h,0,.05,(210,212,212),'metal',6); S.box(.05,1.0,h-2.7,h-.1,-.015,.015,c,'peint'); S.poly([(.05,h-2.7,-.02),(1.,h-2.7,-.02),(1.,h-.1,-.02),(.05,h-.1,-.02)],(0,0,-1),c,'peint'); S.seg=None
def antibruit(S,L,H,c=(104,82,72)):
    "mur antibruit de modules de terre cuite brune : poteaux, lits horizontaux, tête en béton"
    from shapely.geometry import LineString
    q=LineString(L); n=max(1,round(q.length/4.)); T=[q.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]; R=random.Random(int(L[0][0]))
    for i in range(n):
        a,b=Wsl(*T[i]),Wsl(*T[i+1]); si=int(T[i][0]); g=ysl(*T[i]) if T[i][1]>19.5 else float(T_['hS'][min(si,len(T_['hS'])-1)]); h=np.interp((i+.5)/n,np.linspace(0,1,len(H)),H); S.g=g; LL=seg(S,a,b)
        if (Wsl(T[i][0],T[i][1]-9)-a)@S.seg[2]<0: S.seg=(S.seg[0],S.seg[1],-S.seg[2])
        cc=sh(c,R.choice((.86,.94,1.,1.06)))
        for e,d in((1,0),(-1,-.35)): S.poly([(0,-1.2,d),(LL,-1.2,d),(LL,h,d),(0,h,d)],(0,0,e),cc if e>0 else sh(cc,.8),'appareil')
        for y in np.arange(.5,h,.5): S.box(0,LL,y-.035,y+.035,0,.05,sh(cc,.62),'beton',cot=0)
        S.box(-.12,.12,-1,h+.05,-.35,.12,(132,122,112),'beton'); S.box(0,LL,h,h+.16,-.42,.08,(146,136,124),'beton',cot=0); S.seg=None
T_=T
def maisonnette(m,t=(172,104,82)): return dict(fac=barre,mur=m,toit='tuile',ctoit=t,et=2.7,pas=3.4,w=1.2,dep=2.6,ht=1.5)
A1=dict(fac=barre,mur=(224,220,210),toit='tuile',ctoit=(168,96,76),pas=3.3,dep=4.4,ht=1.9)
# indice du plan : (style, hauteur imposée ou None, percentile)
L_={
 # Moulin à Vent, rive droite
 11:(dict(fac=garage,mur=(52,50,52),toit='plat',ctoit=(90,90,90),tt=1.2),None),12:(dict(fac=barre,mur=(206,203,196),toit='plat',ctoit=(196,196,192),et=2.75,pas=3.0,w=1.0,w2=1.0,bandes=((.24,3.4,(178,70,56)),),tech=2),None),
 14:(dict(fac=tole,mur=(176,26,34),hs=3.0,toit='plat',ctoit=(120,116,112),tr=9,pan=dict(route=[(2,6.2,-4.6,-.4,(238,236,230),.3),(2.5,5.7,-4.1,-.9,(188,22,34),.34),(11,-.2,0,-2.4,(84,66,58))],amont=[(1.5,5.5,-4.4,-.5,(238,236,230),.3)])),None),
 15:(dict(fac=garage,mur=(96,98,102),toit='plat',ctoit=(110,116,124)),None),21:(dict(fac=garage,mur=(44,62,116),bas=(60,76,124),toit='plat',ctoit=(150,154,156)),None),
 25:(dict(fac=barre,mur=(232,231,226),et=2.8,pas=2.9,w=1.0,w2=1.0,toit='plat',ctoit=(196,198,198),couleurs=((236,206,40),(206,96,140),(120,124,130),(210,212,210)),bandes=((.06,1.6,(96,98,104)),),tech=1,fond=0),None),24:(dict(fac=garage,mur=(150,26,34),toit='plat'),None),
 60:(dict(fac=garage,mur=(150,152,152),toit='plat',ctoit=(96,100,102)),None),
 128:(dict(fac=etages,mur=NOIR,et=3.7,toit='plat',ctoit=(92,96,100),v=((66,80,92),(58,70,82),(74,90,102)),pan=dict(route=[(3,9,-1.9,-.6,(236,236,232)),(16,22,-1.9,-.6,(196,32,38))],amont=[(8,18,-2.1,-.5,(236,236,232))])),None),124:(dict(fac=tole,mur=(150,154,156),toit='plat'),None),
 143:(dict(fac=garage,mur=NOIR,toit='plat',ctoit=(66,68,70),port=((.3,.52,(232,232,230)),(.62,.8,(120,124,120))),pan=dict(route=[(2,9,-1.5,-.4,(206,208,208)),(12,16,-1.5,-.4,(232,232,230))])),None),142:(dict(fac=tole,mur=(150,154,156),toit='plat'),None),
 155:(dict(fac=garage,mur=(70,74,80),tt=1.6,toit='plat',ctoit=(120,128,118),v=1,port=((.0,.17,(234,235,233)),),pan=dict(route=[(-40,-22,-1.6,-.3,(60,78,96)),(1.5,7,-1.4,-.4,(40,44,48))])),None),
 178:(dict(fac=garage,mur=(58,56,56),toit='plat',ctoit=(118,122,128),port=((.06,.3,(150,150,146)),(.6,.72,(214,214,210))),pan=dict(route=[(6,14,-1.4,-.4,(206,206,200)),(44,50,-1.5,-.3,(176,146,92))])),None),
 197:(dict(fac=garage,mur=(48,46,48),toit='plat',ctoit=(110,110,112),pan=dict(route=[(4,12,-1.5,-.4,(206,206,204)),(22,30,-1.5,-.4,(206,206,204)),(40,44.5,-2.2,1.6,(186,28,36))])),None),204:(dict(fac=garage,mur=(120,124,128),toit='zinc',ctoit=(196,200,202),ht=1.2,pan=dict(route=[(10,22,-1.5,-.4,(40,42,46))])),None),
 193:(dict(fac=tole,mur=(200,196,186),toit='plat'),3.),
 # station-service et hypermarché
 224:(dict(fac=tole,mur=(28,62,140),toit='plat',ctoit=(196,200,202),hs=.1,pan=dict(route=[(0,-.01,-1.2,-.05,(236,236,232))])),None),225:(dict(fac=tole,mur=(32,64,142),toit='plat',ctoit=(170,172,170)),None),222:(dict(fac=garage,mur=(150,152,152),toit='plat',ctoit=(206,206,200)),None),
 # Grand Parilly
 236:(dict(fac=garage,mur=(92,94,98),toit='plat',ctoit=(140,130,110)),None),
 # rive gauche
 20:(dict(fac=barre,mur=(236,235,230),et=2.8,pas=2.8,w=1.3,w2=.9,toit='plat',ctoit=(150,120,104),bandes=((.33,.5,(150,150,148)),(.67,.5,(150,150,148))),tech=2,fond=0,pan=dict(route=[(0,-.01,-.2,1.3,(238,236,232),.5)])),None),
 22:(dict(A1,mur=(222,216,204)),None),33:(dict(A1,mur=(222,216,204)),None),31:(dict(A1),None),211:(dict(A1,mur=(230,226,216)),None),218:(dict(A1,mur=(230,226,216)),None),215:(dict(A1,mur=(226,220,208)),None),217:(dict(A1,mur=(226,220,208)),None),
 210:(dict(fac=garage,mur=(206,208,206),toit='plat',ctoit=(226,228,226)),None),219:(dict(fac=tole,mur=(210,212,210),toit='plat'),None),
 229:(dict(fac=tole,mur=(222,222,218),toit='plat'),3.),230:(dict(fac=tole,mur=(222,222,218),toit='plat'),3.),
 235:(dict(fac=garage,mur=(66,70,76),bas=(206,206,202),tt=2.2,toit='plat',ctoit=(176,178,176),port=((.32,.72,(228,229,226)),),pan=dict(route=[(4,14,-1.7,-.4,(206,208,208)),(-12,-6,-3.6,.2,(24,24,26)),(-5.6,-2.4,-3.2,-.5,(196,34,40)),(48,62,1.0,2.4,(244,210,40),.4)])),None),
 240:(dict(fac=garage,mur=(48,62,58),bas=(180,182,180),tt=1.6,toit='plat',ctoit=(170,172,172),pan=dict(route=[(4,10,-1.4,-.3,(206,208,208)),(24,28,-3.4,-.2,(22,22,24)),(29,33,-3.4,-.2,(188,32,38))])),None),
 241:(dict(fac=garage,mur=(56,60,62),bas=(170,172,170),tt=1.7,toit='plat',ctoit=(170,172,172),port=((.36,.62,(232,233,230)),),pan=dict(route=[(4,12,-1.5,-.4,(206,208,208)),(28,38,-3.2,-1.4,(24,26,28),.75)])),None),
 233:(dict(fac=garage,mur=(120,116,110),toit='plat'),None),
 254:(dict(fac=barre,mur=(226,224,216),et=2.85,pas=3.2,toit='plat',ctoit=(196,194,188),tech=3,fond=0),None),257:(dict(fac=barre,mur=(226,224,216),et=2.85,pas=3.2,toit='plat',ctoit=(196,194,188),tech=3,fond=0),None),253:(dict(fac=barre,mur=(206,202,192),toit='plat'),None),255:(dict(fac=barre,mur=(206,202,192),toit='plat'),None),259:(dict(fac=barre,mur=(206,202,192),toit='plat'),None),
 # Parilly est, rive droite
 252:(dict(fac=tole,mur=(150,150,144),toit='plat'),None),258:(dict(fac=barre,mur=(216,214,206),et=2.8,toit='plat',ctoit=(190,190,186),tech=2,bandes=((.5,2.6,(150,160,170)),)),None),
 309:(dict(fac=barre,mur=(204,204,200),et=2.8,pas=2.9,toit='plat',ctoit=(120,122,124),tech=1,fond=0,bandes=((.5,3.2,(236,236,232)),)),None),315:(dict(fac=barre,mur=(214,208,196),et=3.0,toit='plat',ctoit=(150,104,88),fond=0),None),330:(dict(fac=barre,mur=(198,200,200),et=2.8,pas=2.9,toit='plat',ctoit=(120,122,124),tech=1,fond=0,bandes=((.5,3.2,(236,236,232)),)),None),
 365:(dict(fac=garage,mur=(186,184,176),toit='plat',ctoit=(196,194,186)),None),
}
for i in(262,268,269,270,282,338,342,347,348,352,356,366,266,267,292): L_[i]=(maisonnette((226,214,194) if i%2 else (214,200,178)),None)
for i in(43,44,49,51,53,55,67,68,72,75,78,79,94,93,96,99,102,104): L_[i]=(maisonnette((222,208,188) if i%2 else (232,224,208)),None)
for i in(114,115,116,121,122,123,134,137,139,144,145,154,157,160,165,168,176,177,179,182,183,186,188,189,190,192,198,200,201,202,203,205,207): L_[i]=(dict(fac=barre,mur=(232,230,224),toit='plat',ctoit=(120,122,124),et=2.7,pas=3.6,w=1.8),max(2.9,0))
def tours(S,o,g):
    "quatre volumes de bureaux vitrés décalés, cadres noirs"
    for s0,s1,l0,l1,h in((12817,12826,116,148,33.5),(12827.5,12836,106,140,29),(12843,12851,104,138,30.5),(12852.5,12861,112,146,35.5)):
        oo=dict(c=[tuple(Wsl(*p)) for p in((s0,l0),(s1,l0),(s1,l1),(s0,l1))],s=[s0,s1]); batir2(S,oo,dict(fac=etages,mur=(52,56,62),et=3.4,w=1.5,toit='plat',ctoit=(196,198,198),v=((70,92,112),(60,80,100),(84,108,128)),men=(60,64,70)),h,1,g)
def arcade(S):
    "restaurant à toit de tôle verte et pignons à redents ; relais rouge au grand toit"
    P19=[tuple(p) for p in BL[19]['c']]; H=4.6; P,g,_=batir2(S,BL[19],dict(fac=barre,mur=(232,222,196),toit='fibro',ctoit=(30,122,72),corn=(30,112,66),dep=9.5,ht=4.6,pas=3.8,w=1.8,w2=1.4),H)
    for s in(11006.5,11017.5):
        rep(S,s,48.2); S.seg=(S.seg[0],S.seg[1],S.seg[2]*(1 if (Wsl(s,40)-Wsl(s,48))@S.seg[2]>0 else -1)); S.g=g
        for k in range(5): S.box(-3.8+k*.75,3.8-k*.75,(0 if k==0 else H+(k-1)*.75),H+k*.75,0,.4,(236,228,204),'enduit')
        aplat(S,-1.6,1.6,H+.3,H+1.7,(30,122,72),.46); S.seg=None
    E=[(P,g,9)]
    r=(158,26,32); P,g,_=batir2(S,BL[23],dict(fac=garage,mur=r,bas=(120,24,28),tt=2.0,toit='plat',ctoit=(150,46,44),w=2.2,men=(238,234,226)),4.4); E.append((P,g,10))
    # grand toit rouge à deux pans, croisillons blancs
    a,b=11059.5,11080.5; l0,l1=39.5,54.; z=[Wsl(*p) for p in((a,l0),(b,l0),(b,l1),(a,l1))]; S.g=0; k0,k1=Wsl(a+1.5,(l0+l1)/2),Wsl(b-1.5,(l0+l1)/2)
    for q in((z[0],z[1],k1,k0),(z[3],z[2],k1,k0)): face(S,[pt3(q[0],g+4.2),pt3(q[1],g+4.2),pt3(q[2],g+10.6),pt3(q[3],g+10.6)],(176,32,38),'nervure',(0,1,0))
    for p,q,k in((z[0],z[3],k0),(z[1],z[2],k1)): d=k-(k0+k1)/2; face(S,[pt3(p,g+4.2),pt3(q,g+4.2),pt3(k,g+10.6)],(150,26,32),'bois',(d[0],0,d[1]))
    rep(S,11047,38.5); S.g=g; [S.box(x,x+4.6,0,3.0,-.12,.12,(166,28,34),'bois') for x in(0,5.2)]; [poutre(S,(x+.1,.1+f*2.8,-.16),(x+4.5,2.9-f*2.8,-.16),.2,(238,236,230)) for x in(0,5.2) for f in(0,1)]; S.seg=None
    return E
def ilot27(S):
    "longue halle commerciale : concession au verre bombé, puis magasins"
    o=BL[27]; P=np.array(Pg(o['c']).simplify(.25).exterior.coords)[:-1]; g=10.3; E=[(np.array(o['c']),g,11)]; S.R=random.Random(3)
    def bloc(L,H,st,gg=g): oo=dict(c=[tuple(Wsl(*p)) for p in L],s=[L[0][0],L[1][0]]); batir2(S,oo,st,H,1,gg)
    bloc([(11122,53),(11126,45),(11133,42.8),(11168,42.4),(11166,69),(11120,69)],7.0,dict(fac=garage,mur=(206,209,210),bas=(210,212,212),tt=1.7,w=3.4,toit='plat',ctoit=(140,144,146),port=((.42,.6,(22,58,140)),),pan=dict(route=[(3,9,-1.3,-.4,(24,62,146)),(-10,-4,-1.3,-.4,(24,62,146))])))
    bloc([(11118,69),(11150,69),(11150,107),(11112,107)],6.6,dict(fac=tole,mur=(150,154,158),toit='plat',ctoit=(140,144,146)))
    G_=(150,155,160); H=9.0
    bloc([(11198.5,38),(11352,46.5),(11346,110),(11192,84)],H,dict(fac=tole,mur=G_,tr=7,toit='plat',ctoit=(130,132,132),pan=dict(amont=[(2,16,-3.6,-1,(232,232,230)),(4,10,-3.2,-1.4,(196,30,110))])))
    f=lambda s:38+(s-11198.5)*(8.5/153.5)-.15
    def dev(s0,s1,u,v,c,ep=.3,mat='peint'):
        a,b=Wsl(s0,f(s0)),Wsl(s1,f(s1)); S.g=g; L=seg(S,a,b); 
        if (Wsl(s0,f(s0)-9)-a)@S.seg[2]<0: S.seg=(S.seg[0],S.seg[1],-S.seg[2])
        S.box(0,L,u,v,-.2,ep,c,mat); S.seg=None
    dev(11214,11219,0,4.4,(120,124,128),.12,'persienne'); dev(11276,11281,0,4.6,(116,120,124),.12,'persienne'); dev(11284,11287.5,0,3.4,(120,124,128),.12,'persienne')
    dev(11242,11271,0,8.6,(196,146,58),.35,'bois'); dev(11246,11267,.2,4.6,(38,40,44),.5); dev(11247,11266,.4,4.2,(60,70,78),.56,'verre'); dev(11252,11262,5.4,8.0,(28,24,28),.6); dev(11253,11261,5.9,7.5,(206,30,118),.66)
    dev(11234.5,11237.5,1.0,9.6,(226,92,34),.55); dev(11272,11274.5,.6,8.6,(34,50,110),.5)
    dev(11291,11332,4.0,9.4,(122,82,70),.5,'nervure'); dev(11293,11330,.3,3.6,(54,60,66),.3,'verre'); dev(11297,11312,3.0,4.2,(182,28,36),.7); dev(11303,11307,5.4,8.4,(238,236,232),.62); dev(11303.6,11306.4,6.0,7.8,(192,28,38),.68)
    dev(11320,11334,5.4,7.6,(226,216,194),.55); dev(11320.5,11333.5,5.8,7.0,(52,62,70),.6,'verre'); dev(11334,11345,0,8.4,(40,38,38),.5); dev(11334.5,11344.5,.3,3.2,(60,70,78),.56,'verre'); dev(11345,11352,0,9.0,(44,44,48),.5); dev(11345,11352,4.6,6.8,(228,96,32),.62)
    # enseignes de toiture : châssis et aplats de couleur
    for a,b,c,u,h in((11312,11322,(196,28,38),1.2,2.6),(11337,11344,(34,140,74),1.4,1.8),(11346.5,11352,(28,72,150),1.2,2.2)):
        rep(S,a,f(a)+3); S.g=g+H; S.seg=(S.seg[0],S.seg[1],S.seg[2]*(1 if (Wsl(a,f(a)-9)-Wsl(a,f(a)))@S.seg[2]>0 else -1)); L=b-a
        S.box(0,L,u,u+h,-.12,.12,c,'peint'); S.poly([(0,u,-.13),(L,u,-.13),(L,u+h,-.13),(0,u+h,-.13)],(0,0,-1),sh(c,.7),'metal'); [S.box(x-.06,x+.06,0,u,-.06,.06,(96,98,100),'metal') for x in np.linspace(.4,L-.4,4)]; S.seg=None
    totem(S,11150.5,26.2,9.0,2.6,[(.62,(206,210,212)),(.38,(22,58,140))],.6); totem(S,11215,24.6,8.4,1.2,[(1.,(214,216,216))],.4); totem(S,11336.5,25.4,9.2,1.0,[(1.,(222,224,224))],.35)
    rep(S,11293,25); [S.box(x-.2,x+.2,-.5,3.4,-.2,.2,(196,198,196),'metal') for x in(0,)]; S.box(-.3,.3,3.4,7.4,-2.2,2.2,(38,76,56),'peint'); S.box(-.34,.34,3.9,6.8,-1.6,-.2,(246,196,36),'peint'); S.seg=None
    totem(S,10979,24.8,7.2,2.0,[(.55,(166,24,34)),(.45,(230,228,222))],.5); 
    return E
IBL=(8,104,196);IJA=(255,214,10)
def bleu_jaune(S):
    "magasin d'ameublement : grande boîte de tôle claire, aplats bleus soulignés de jaune, aplat orange"
    o=BL[239]; H=17.6; P,g,_=batir2(S,o,dict(fac=tole,mur=(204,208,210),tr=8,hs=3.4,toit='plat',ctoit=(176,176,164),tech=3),H); l=53.7
    panneau_route(S,12931,12982,l,g,7.6,14.6,IBL,.35,None); panneau_route(S,12941,12972,l,g,9.7,12.6,IJA,.42); panneau_route(S,12918.5,12930,l,g,7.9,14.2,(214,92,58),.35)
    panneau_route(S,13054.5,13059.2,l,g,3.4,H-.2,IBL,.35)
    # volume d'angle plus haut, face tournée vers l'amont
    a,b=Wsl(12870.8,54),Wsl(12870.8,96); S.g=g; L=seg(S,a,b); S.seg=(S.seg[0],S.seg[1],S.seg[2]*(1 if (Wsl(12860,54)-a)@S.seg[2]>0 else -1)); S.box(.4,15,9.4,15.8,-.2,.35,IBL,'peint'); S.box(3.4,12.2,11.2,14,.35,.42,IJA,'peint'); S.box(0,42,5.2,7.8,-.2,.12,(48,60,70),'verre'); S.seg=None
    panneau_route(S,12871,12877,l,g,9.4,15.8,IBL,.35);  panneau_route(S,12871,12893,l,g,5.2,7.8,(48,60,70),.12)
    return [(P,g,H)]
def vert_blanc(S):
    "magasin de bricolage : boîte claire en arc, grand aplat blanc et carré vert, damier noir au pied"
    o=BL[234]; H=13.6; P,g,_=batir2(S,o,dict(fac=tole,mur=(198,202,204),tr=7,hs=3.0,toit='plat',ctoit=(150,142,118),tech=3),H); VE=(112,192,46); Q=np.array(o['c']); s,l=np.array(o['s']),np.array(o['l']); R=random.Random(11)
    F_=[(i,(i+1)%len(Q)) for i in range(len(Q)) if np.hypot(*(Q[(i+1)%len(Q)]-Q[i]))>5]
    for i,j in F_:
        a,b=Q[i],Q[j]; m=(a+b)/2; sm,lm=[float(v[0]) for v in sl(np.array([m[0]]),np.array([m[1]]))]
        if lm>118 or sm>12846: continue
        if s[i]>s[j]: a,b=b,a
        S.g=g; L=seg(S,a,b); X,Z,tx,tz=[v[0] for v in frame(G,np.array([sm]))]; S.seg=(S.seg[0],S.seg[1],S.seg[2]*(1 if S.seg[2]@np.array([tz,-tx])>0 else -1))
        if L>22 and sm<12800: x=L*.22; S.box(x,x+5,7.0,11.6,-.2,.35,VE,'peint'); S.box(x-26 if x>27 else x+5.3,x-.3 if x>27 else min(L-.5,x+32),7.0,11.6,-.2,.35,(238,239,236),'peint'); S.box(x-26 if x>27 else x+5.3,x-.3 if x>27 else min(L-.5,x+32),7.0,7.5,.35,.42,VE,'peint')
        if 12700<sm<12722 and L>8: S.box(.2,L-.2,H-6.4,H-1.2,-.2,.3,(240,241,238),'peint')
        if 12726<sm<12737: S.box(L*.3,L*.3+5.6,H-6.8,H-.6,-.2,.35,VE,'peint')
        if 12703<sm<12709: S.box(.1,1.6,2.5,H-.4,-.2,.36,VE,'peint')
        if sm>12780:
            for k in range(int(L/1.9)):
                for q in range(3):
                    if (k+q)%2 or R.random()<.25: S.q(k*1.9,k*1.9+1.7,.8+q*1.7,2.3+q*1.7,.05,R.choice(((34,36,40),(46,48,52),(232,234,232))),'peint')
        if sm>12800: S.box(max(0,L-11),L,H-4.6,H+.1,-.2,.35,VE,'peint')
        S.seg=None
    return [(P,g,H)]
def dealer220(S):
    "grande concession à trois niveaux, angle arrondi, têtes de bandeau sombres, extrémités marine ; bureaux verts derrière"
    o=BL[220]; E=[]; P,g,_=batir2(S,o,dict(fac=etages,mur=(46,48,54),et=4.4,w=2.6,toit='plat',ctoit=(140,136,120),v=((70,98,104),(60,86,94),(82,112,116)),men=(206,208,208),pan=dict(route=[(1,8,-1.6,-.2,(206,208,208)),(16,22,-1.6,-.2,(206,208,208)),(34,40,-1.6,-.2,(206,208,208)),(52,58,-1.6,-.2,(206,208,208)),(20,58,4.6,6.0,(232,234,232))])),13.2,-1); E.append((P,g,14))
    for a,b in((12258,12264),(12329,12335)): panneau_route(S,a,b,-43.7,g,.2,13.6,(30,54,112),.4,None,-1)
    oo=dict(c=[tuple(Wsl(*p)) for p in((12246,-91),(12290,-90),(12290,-74),(12246,-75))],s=[12246,12290]); batir2(S,oo,dict(fac=etages,mur=(196,204,150),et=3.3,w=1.4,toit='plat',ctoit=(170,170,160),v=((176,190,120),(150,168,110),(196,206,150)),men=(224,226,214)),27.0,-1,g)
    return E
def hyper(S):
    "hypermarché : façade courbe, verre sombre à gauche, blanc à droite, aplats bleu et rouge"
    o=BL[228]; P=np.array(Pg(o['c']).simplify(.6).exterior.coords)[:-1]; s,l=sl(P[:,0],P[:,1]); g=16.0; H=10.5; S.R=random.Random(5); n=len(P); A=0
    for i in range(n):
        a,b=P[i],P[(i+1)%n]; lm=(l[i]+l[(i+1)%n])/2; sm=(s[i]+s[(i+1)%n])/2
        if lm>205 or np.hypot(*(b-a))<.5: continue
        S.g=g; L=seg(S,a,b); c=np.array(P.mean(0)); S.seg=(S.seg[0],S.seg[1],S.seg[2]*(1 if S.seg[2]@((a+b)/2-c)>0 else -1)); v=sm>12445
        if v: S.mur(0,L,-1.5,H,[],(34,44,46),'verre'); S.box(0,L,H-2.6,H+.2,-.1,.25,(24,54,46),'metal',cot=0); [S.box(x-.05,x+.05,0,H-2.6,0,.1,(90,96,98),'metal') for x in np.arange(0,L,2.2)]
        else: S.mur(0,L,-1.5,H,[],(234,235,232),'nervure')
        S.seg=None
    S.g=g; toits(S,P,H,dict(toit='plat',ctoit=(176,180,180)))
    k=np.argmin(np.hypot(s-12428,l-116)); rep(S,12405,128); S.g=g+H; S.seg=(S.seg[0],S.seg[1],S.seg[2]*(1 if (Wsl(12405,60)-Wsl(12405,128))@S.seg[2]>0 else -1)); S.box(0,22,1.0,3.4,-.15,.15,(24,76,160),'peint'); S.box(22.6,26,.8,3.8,-.15,.15,(206,34,44),'peint'); [S.box(x-.07,x+.07,0,1,-.07,.07,(96,98,100),'metal') for x in(1,8,15,21,24)]; S.seg=None
    return [(P,g,H)]
CP=json.load(open(D+'cotes_ponts.json')) if os.path.exists(D+'cotes_ponts.json') else {}
if __name__=='__main__':
    S=Bati(); M={}; E=[]
    def lot(s0,k0): [M.setdefault(int(np.clip(s0//100,107,140)),[]).append(j) for j in range(k0,len(S.P))]
    for i,(st,H) in sorted(L_.items()):
        o=BL[i]; k0=len(S.P); cote=1 if np.mean(o['l'])>0 else -1; h=H if H else max(2.6,Hb(o,70 if i in(25,12,20) else 50)); 
        if st['fac'] is garage: h=max(4.6,h)
        P,g,_=batir2(S,o,dict(st),h,cote); E.append((P,g,h)); lot(float(np.mean(o['s'])),k0)
    for fn,s in((pignons,11490),(arcade,11050),(ilot27,11240),(bleu_jaune,12950),(vert_blanc,12780),(dealer220,12285),(hyper,12460)): k0=len(S.P); E+=fn(S); lot(s,k0)
    k0=len(S.P); tours(S,BL[237],ysl(12840,110)); lot(12840,k0); E.append((np.array(BL[237]['c']),17,35))
    # drapeaux et totems des concessions
    R=random.Random(2)
    for s,l,h,c in [(11176+k*5,26.5,6.4,q) for k,q in enumerate(((206,40,120),(236,236,232),(236,120,160)))]+[(11652+k*9,40,5.2,(236,236,232)) for k in range(4)]+[(12026+k*7,39,5.6,(206,52,50)) for k in range(8)]+[(12798+k*6,-34,5.6,(232,232,230)) for k in range(3)]: k0=len(S.P); drapeau(S,s,l,h,c); lot(s,k0)
    for q in((11889,40.5,8.,2.2,[(.6,(40,40,44)),(.4,(186,28,36))]),(11934,38.5,6.5,2.4,[(.5,(120,122,124)),(.5,(188,30,38))]),(12312,40,9.5,2.6,[(.4,(150,24,34)),(.35,(196,30,40)),(.25,(60,62,66))]),(12330,42,5.,3.,[(.3,(200,202,202)),(.7,(28,66,146))])): k0=len(S.P); totem(S,*q); lot(q[0],k0)
    # auvent de la station
    k0=len(S.P); rep(S,12296,40); [S.box(x-.2,x+.2,-.3,5,d-.2,d+.2,(206,208,206),'metal') for x in(0,14) for d in(-3,3)]; S.box(-3,18,5,6.1,-6,6,(28,64,146),'peint'); S.poly([(-3,6.1,-6),(18,6.1,-6),(18,6.1,6),(-3,6.1,6)],(0,1,0),(196,200,202),'metal'); S.seg=None; lot(12300,k0)
    # murs antibruit
    for L,H in(([(13504,17.5),(13560,17.4),(13620,17.4),(13676,17.5)],[2.6,5.2,5.4,5.2,4.6]),([(13690,24.6),(13740,22.4),(13800,21.1),(13850,20.8),(13905,19.7),(13950,18.5),(13988,17.8)],[2.8,3.2,3.4,4.6,4.8,5.6,5.8]),([(14014,17.9),(14050,18.1),(14099,19.8)],[3.4,3.0,2.4])): 
        for a,b in zip(L[:-1],L[1:]): k0=len(S.P); i=L.index(a); u=len(L)-1; h=[np.interp(i/u,np.linspace(0,1,len(H)),H),np.interp((i+1)/u,np.linspace(0,1,len(H)),H)]; antibruit(S,[a,b],h); lot((a[0]+b[0])/2,k0)
    k0=len(S.P); antibruit(S,[(13446,-32),(13480,-34),(13524,-32)],[1.8,2.6,2.6]); lot(13480,k0)
    # ---- ponts
    yS=lambda s:float(T_['hS'][int(s)]); yN=lambda s:float(T_['hN'][int(s)])
    import quai_mesh as QM
    for a,b in((10700,10760),(10838,10912),(10912,10984),(12521,12599),(13187,13251),(13527,13547),(13963,14010)):
        k0=len(S.P); r=range(a,b+1,4); tablier(S,PD.a7(T_,a,b,'S'),[yS(s)-.12 for s in r],1.35,cor=.05,rail=None,dessus=0); 
        if a<13900: tablier(S,PD.a7(T_,a,b,'N'),[yN(s)-.12 for s in r],1.35,cor=.05,rail=None,dessus=0)
        if a in(12521,13187):   # la contre-allée franchit la même rue
            kk=np.arange(a,b+.1,2.); g1=np.interp(kk,*np.array(QM.KG).T)-.2; g2=np.interp(kk,*np.array(QM.KD).T)+.5; tablier(S,[_ for _ in(PD._sl(zip(kk,g1)),PD._sl(zip(kk,g2)))],[float(QM.alt(s,18))-.1 for s in r],1.25,cor=.1,rail='gliss',dessus=0)
        for l0,l1,y in((.8,11,yS),(-11.5,-3,yN))+(((15.5,24.5,yS),) if a in(12521,13187) else ()):
            for s in(a+.6,b-.6)+((a+(b-a)/3,b-(b-a)/3) if b-a>50 else ((a+b)/2,)):
                if a>13900 and l0<0 or a==10700: continue
                n_=2 if l1-l0<10.5 else 3
                if s in(a+.6,b-.6): culee(S,Wsl(s,l0-1.2),Wsl(s,l1+1.2),y(s)-1.2)
                else: [pile(S,*Wsl(s,l),(np.array(Wsl(s,l+1))-np.array(Wsl(s,l))),y(s)-1.3,(.45,.4),.6) for l in np.linspace(l0+1,l1-1,n_)]
        lot((a+b)/2,k0)
    k0=len(S.P); n=10; E_=PD.v6(); A,B=resample(E_[0],n),resample(E_[1],n); top=np.interp(np.linspace(0,1,n+1),np.linspace(0,1,25),CP['V6']); print('pont 12060',top.round(1)); tablier(S,E_,top,1.3,cor=.25,rail='garde',lignes=((.1,.16,0),(.33,.12,1),(.55,.2,0),(.76,.12,1),(.92,.16,0)))
    for l in(-13.6,-.45): 
        for t in(.2,.5,.8): f=np.interp(l,(-24,42),(0,1)); a,b=[np.array([np.interp(f,np.linspace(0,1,n+1),Q[:,k]) for k in(0,1)]) for Q in(A,B)]; p=a*(1-t)+b*t; pile(S,p[0],p[1],b-a,float(np.interp(f,np.linspace(0,1,n+1),top))-1.25,(.5,.4),.6)
    # côté droit : colonnes rondes dans le terre-plein à glissière, entre les deux voies de sortie et la rue
    f=np.interp(23.2,(-24,42),(0,1)); a,b=[np.array([np.interp(f,np.linspace(0,1,n+1),Q[:,k]) for k in(0,1)]) for Q in(A,B)]
    for t in(.2,.5,.8): p=a*(1-t)+b*t; sp,lp=[float(v[0]) for v in sl(p[:1],p[1:])]; rep(S,sp,lp); y0=float(QM.alt(sp,lp)); S.g=0; S.cyl(0,y0-.5,float(np.interp(f,np.linspace(0,1,n+1),top))-1.2,0,.46,BET,'beton',14); S.seg=None
    culee(S,A[0],B[0],top[0]-.4)
    ra=lambda s_: float(np.interp(s_,(12058,12066),(top[-3],top[-3])))
    culee(S,Wsl(12057,34.0),Wsl(12092,34.0),float(top[-3])-1.2)
    for i in(n,): culee(S,A[i],B[i],top[i]-.4)
    lot(12065,k0)
    # ---- voies ferrées sous la D383 (reprises du tronçon précédent) et tramway des États-Unis
    RAILS=[[(10672,-24),(10703,-7),(10719,6.5),(10731,16.3),(10767,46),(10798,72)],[(10700,-40),(10729,-6.7),(10742,7.1),(10750,16.3),(10790,51)]]
    for L in RAILS: k0=len(S.P); voie(S,L); lot(np.mean([p[0] for p in L]),k0)
    # lignes à haute tension
    PY=[]
    for s,l,h in((10735,118,45),(11505,96,34),(11700,92,33),(11905,88,33),(12030,86,33)): k0=len(S.P); PY.append(pylone_tube(S,s,l,h,0,(120,122,120))); lot(s,k0)
    # sol de secours sous le décor : grille à la couleur de l'orthophoto, juste sous le terrain net
    from ortho import sample
    pas=10.
    for c in range(107,141):
        for l0,l1 in((-240,-20),(30,240)):
            s_=np.arange(c*100,c*100+101,pas); l_=np.arange(l0,l1+1,pas); SS,LL=np.meshgrid(s_,l_,indexing='ij'); X,Z,tx,tz=[v.reshape(SS.shape) for v in frame(G,SS.ravel())]; X,Z=X-tz*LL,Z+tx*LL
            q=[(a,b) for a in(-4,-1.3,1.3,4) for b in(-4,-1.3,1.3,4)]; col=np.median([sample(X+a,Z+b,4) for a,b in q],0)[...,::-1]; Y=np.min([val(SPL,(X+a).ravel(),(Z+b).ravel()).reshape(X.shape) for a in(-7,0,7) for b in(-7,0,7)],0)-.45
            ok=np.isfinite(Y)&(Y>-20)&(col.sum(-1)>30); n0=S.k; k0=len(S.P); m=SS.size; idx=np.arange(m).reshape(SS.shape); a,b,c_,d=[v.ravel() for v in(idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:])]; g=ok.ravel(); g=g[a]&g[b]&g[c_]&g[d]
            if not g.any(): continue
            T_i=np.r_[np.c_[a,b,c_][g],np.c_[a,c_,d][g]]; Pq=np.c_[X.ravel(),np.nan_to_num(Y.ravel(),nan=0),Z.ravel()]; Pq[~ok.ravel()]=Pq[ok.ravel()][0]; w=T_i[0]; ny=np.cross(Pq[w[1]]-Pq[w[0]],Pq[w[2]]-Pq[w[0]])[1]; T_i=T_i if ny>0 else T_i[:,::-1]
            S.P.append(Pq); S.N.append(np.tile([0,1,0,0],(m,1)).astype(float)); S.C.append(np.c_[np.clip(col.reshape(-1,3)*(.66,.63,.58),0,255),np.full(m,F['peint']*16+8)]); S.I.append(T_i+S.k); S.k+=m; M.setdefault(c,[]).append(len(S.P)-1)
    json.dump(PY,open(D+'pyl.json','w')); pickle.dump(E,open(D+'rue.pkl','wb')); tot=0
    import glob; [os.remove(f) for f in glob.glob(OUT+'i[0-9]*.bin')]
    for c,J in sorted(M.items()):
        v=np.concatenate([S.P[j] for j in J]);n=np.concatenate([S.N[j] for j in J]);col=np.concatenate([S.C[j] for j in J]); o=0; I=[]
        for j in J: b0=S.I[j].min(); I.append(S.I[j]-b0+o); o+=len(S.P[j])
        i=np.concatenate(I); lo=v.min(0);ex=(v.max(0)-lo).clip(1e-3);nv=len(v);p=np.zeros((nv,4),np.uint16);p[:,:3]=np.round((v-lo)/ex*65535); n3=n[:,:3]*ex; n3/=np.linalg.norm(n3,axis=1,keepdims=True)+1e-12; nn=np.zeros((nv,4),np.int8);nn[:,:3]=np.round(n3*127);nn[:,3]=np.round(np.clip(n[:,3],0,1)*127)
        open(OUT+f'i{c}.bin','wb').write(np.array([nv,i.size],np.uint32).tobytes()+np.r_[lo,ex].astype('<f4').tobytes()+p.tobytes()+nn.tobytes()+col.astype(np.uint8).tobytes()+i.astype(np.uint16 if nv<65536 else np.uint32).tobytes()); tot+=i.size//3; print(c,nv,i.size//3,end=' | ')
    print('\ntotal',tot)
