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
BG=(236,232,222); TU=dict(toit='tuile',ctoit=(170,100,78),dep=3.6,ht=1.9)
ENDS=((226,214,194),(232,224,208),(216,200,178),(236,230,220),(222,206,186),(210,196,180))
def T16(**k): return dict(dict(fac=barre,mur=(238,235,226),et=2.8,pas=2.9,w=1.5,w2=1.0,toit='plat',ctoit=(168,172,176),couleurs=((150,190,196),(226,220,206),(206,212,212)),tech=2,fond=0),**k)
RB=dict(fac=barre,mur=(234,232,226),et=2.9,pas=3.6,w=1.2,w2=.9,toit='plat',ctoit=(150,146,138),bandes=((.22,5.2,(152,64,50)),(.8,3.6,(152,64,50))),fond=0,tech=2)
L_={64:(T16(),None),80:(T16(),None),86:(T16(),None),89:(T16(),None),24:(T16(mur=(224,218,204)),None),0:(T16(mur=(216,206,188)),None),
 211:(T16(mur=(216,220,224),couleurs=((176,186,194),(230,232,232)),bandes=((.12,1.2,(176,192,206)),(.38,1.2,(176,192,206)),(.64,1.2,(176,192,206)),(.88,1.2,(176,192,206)))),None),210:(T16(mur=(206,204,196)),None),
 304:(dict(fac=etages,mur=(54,60,64),et=3.4,w=1.9,toit='plat',ctoit=(196,192,180),v=((92,112,122),(76,96,108),(108,128,136),(66,84,94)),men=(40,44,48),tech=3),None),373:(dict(fac=garage,mur=(206,204,196),tt=1.4,toit='plat',ctoit=(158,152,142)),None),
 425:(RB,None),447:(RB,None),467:(RB,None),422:(RB,None),448:(RB,None),469:(RB,None),
 5:(dict(fac=tole,mur=(178,188,194),toit='plat',ctoit=(196,200,202)),None),4:(dict(fac=tole,mur=(236,236,230),toit='plat',ctoit=(240,240,236)),None),6:(dict(fac=tole,mur=(150,138,126),toit='plat',ctoit=(112,96,88)),None),10:(dict(fac=garage,mur=(222,222,214),toit='plat'),None),8:(dict(fac=garage,mur=(96,100,106),toit='plat',ctoit=(90,92,96)),None),
 196:(dict(fac=tole,mur=(206,202,190),tr=9,toit='plat',ctoit=(206,200,186),tech=5),None),205:(dict(fac=tole,mur=(196,202,204),toit='plat',ctoit=(206,210,212)),None),207:(dict(fac=etages,mur=(214,218,218),et=4.,toit='plat',ctoit=(226,228,228)),None),193:(dict(fac=etages,mur=(120,128,136),et=4.2,toit='plat',ctoit=(120,122,124)),None),192:(dict(fac=etages,mur=(196,196,190),toit='plat',ctoit=(176,172,160)),None),
 180:(dict(fac=garage,mur=(196,200,200),toit='plat',ctoit=(54,66,86)),None),178:(dict(fac=tole,mur=(150,160,170),toit='plat',ctoit=(120,130,142)),None),175:(dict(fac=garage,mur=(226,226,220),toit='plat',ctoit=(90,92,94),pan=dict(route=[(0,-.01,-1.3,-.2,(196,30,40))])),None),
 327:(dict(fac=tole,mur=(214,206,190),toit='plat',ctoit=(120,116,110)),None),119:(dict(fac=garage,mur=(222,220,212),toit='plat',ctoit=(196,192,184)),None),51:(dict(fac=tole,mur=(218,218,212),toit='plat',ctoit=(196,196,190)),None),90:(dict(fac=etages,mur=(222,226,228),et=4.,toit='plat',ctoit=(226,230,232)),None),
 60:(dict(fac=barre,mur=(222,216,202),et=2.8,pas=3.,toit='plat',ctoit=(150,142,130),tech=4),None),133:(dict(fac=barre,mur=(206,198,184),et=2.8,pas=2.9,toit='plat',ctoit=(166,158,146),bandes=((.5,3.,(150,140,128)),),tech=2,fond=0),None)}
SAUT={29,30,165,169,184,186,188,189,190,191,187,197,208,137,20,2,1}
def auto(i,o):
    if i in SAUT or min(abs(v) for v in o['l'])>(165 if (o['h'] or 0)>=12 and max(o['l'])>0 and max(o['s'])>14500 else 104): return None
    A=Pg(o['c']).area; h=o['h'] or 0; R=random.Random(i*13)
    if A<34: return None
    if A<340 and h<10.5: return (dict(fac=barre,mur=R.choice(ENDS),et=2.8,pas=3.6,w=1.15,w2=.95,fond=0,**dict(TU,ctoit=R.choice(((170,100,78),(158,92,72),(182,116,90))))),max(3.1,min(h or 5,8.5)))
    if h>=9.5: return (dict(fac=barre,mur=R.choice(((222,216,204),(228,226,218),(212,206,194))),et=2.85,pas=3.1,toit='plat',ctoit=(150,146,138),tech=2,fond=0),h)
    return (dict(fac=garage if h<7 and A<900 else tole,mur=R.choice(((206,204,196),(196,200,200),(214,206,192))),toit='plat',ctoit=(150,148,142)),max(3.2,h or 4))
CP=json.load(open(D+'cotes_ponts.json'))
def cable(S,p,q,h0,h1,c=(150,154,156)):   # garde-corps léger à câbles
    pass
def ruban(S,L,y0,y1,c,f='beton',cote=-1,pas=8.):
    "mur vertical le long de L (s,l), entre deux cotes absolues y0(s), y1(s), visible des deux côtés, avec couronnement"
    from shapely.geometry import LineString
    q=LineString(L); n=max(1,round(q.length/pas)); T=[q.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]
    for p,r in zip(T[:-1],T[1:]):
        a,b=Wsl(*p),Wsl(*r); u=b-a; nn=np.array([-u[1],u[0]])/np.hypot(*u); nn=nn if nn@(Wsl(p[0],p[1]+cote*5)-a)>0 else -nn; e=nn*.32
        lo0,lo1,hi0,hi1=y0(p[0]),y0(r[0]),y1(p[0]),y1(r[0])
        monde(S,[pt3(a,lo0),pt3(b,lo1),pt3(b,hi1),pt3(a,hi0)],c,f,(nn[0],0,nn[1])); monde(S,[pt3(a-e,lo0),pt3(b-e,lo1),pt3(b-e,hi1),pt3(a-e,hi0)],sh(c,.9),f,(-nn[0],0,-nn[1])); monde(S,[pt3(a,hi0),pt3(b,hi1),pt3(b-e,hi1),pt3(a-e,hi0)],sh(c,1.08),f,(0,1,0))
if __name__=='__main__':
    S=Bati(); M={}; E=[]
    def lot(s0,k0): [M.setdefault(int(np.clip(s0//100,141,178)),[]).append(j) for j in range(k0,len(S.P))]
    nb=0
    for i,o in enumerate(BL):
        q=L_.get(i) or auto(i,o)
        if not q: continue
        st,H=q; k0=len(S.P); cote=1 if np.mean(o['l'])>0 else -1; h=H or max(3.2,Hb(o,60)); 
        if st['fac'] is garage: h=max(4.2,h)
        try: P,g,_=batir2(S,o,dict(st),h,cote)
        except Exception as e: print('KO',i,e); continue
        E.append((P,g,h)); lot(float(np.mean(o['s'])),k0); nb+=1
    print(nb,'bâtiments'); T_h=T
    import quai_mesh as QM
    yS=lambda s:float(T_['hS'][int(s)]); yN=lambda s:float(T_['hN'][int(s)]); HM=np.load(D+'mid.npy'); br=lambda s: float(T_['BR'][int(s)])
    # enseigne rouge en toiture de la tour, sans texte
    o=BL[211]; g=[e for e in E if abs(e[0][:,0].mean()-np.mean([c[0] for c in o['c']]))<3][0]; k0=len(S.P); rep(S,17238,54); S.g=g[1]+g[2]; [S.box(x-.08,x+.08,0,1.4,-.1,.1,(90,92,96),'metal') for x in(1,8,15,21)]; S.box(0,22,1.4,3.6,-.15,.15,(200,34,48),'peint'); S.seg=None; lot(17240,k0)
    # aire de Bron : auvent poids lourds, auvent des voitures, totem (couleurs seules)
    k0=len(S.P); rep(S,16009.5,29); S.g=float(QM.alt(16018,40)); R_=(200,30,42)
    for s0,s1,l0,l1,c in((16009,16029,28.,57.,(206,210,212)),(15978.5,15991.5,46.5,58.5,(46,58,78))):
        P_=[Wsl(*p) for p in((s0,l0),(s1,l0),(s1,l1),(s0,l1))]; g_=S.g if s0>16000 else float(QM.alt(15985,50)); yy=5.2
        for a,b in zip(P_,P_[1:]+P_[:1]): S.g=g_; L=seg(S,a,b); m=(a+b)/2+S.seg[2]; S.seg=(S.seg[0],S.seg[1],S.seg[2]*(-1 if Pg(P_).contains(Point(*m)) else 1)); S.box(0,L,yy,yy+1.0,-.2,.1,(238,238,234),'peint'); S.box(0,L,yy+.28,yy+.72,.1,.14,R_,'peint'); S.seg=None
        monde(S,[pt3(p,g_+yy+.95) for p in P_],c,'metal',(0,1,0)); monde(S,[pt3(p,g_+yy+.05) for p in P_],(196,198,196),'metal',(0,-1,0))
        for s in np.linspace(s0+2.5,s1-2.5,3):
            for l in(l0+3,(l0+l1)/2,l1-3): rep(S,s,l); S.g=g_; S.box(-.2,.2,-.3,yy,-.2,.2,(214,214,210),'metal'); S.seg=None
        E.append((np.array(P_),g_,6.5))
    lot(16018,k0); k0=len(S.P); totem(S,15972,29.4,7.6,2.3,[(.12,(206,206,204)),(.16,(226,120,30)),(.44,(60,62,66)),(.28,(238,238,234))],.6); lot(15972,k0)
    # murs : bardage de béton ajouré et lierre, écran de la rampe, mur brun
    def anti(L,H,c):
        for a,b in zip(L[:-1],L[1:]): i=L.index(a); u=len(L)-1; h=[np.interp(i/u,np.linspace(0,1,len(H)),H),np.interp((i+1)/u,np.linspace(0,1,len(H)),H)]; k0=len(S.P); antibruit(S,[a,b],h,c); lot((a[0]+b[0])/2,k0)
    anti([(14099,19.8),(14112,20.2),(14124,20.8)],[2.4,1.6,1.],(104,82,72)); anti([(14868,37.4),(14880,34.6),(14892,32.8),(14904,31.0),(14916,29.1),(14928,27.5),(14942,25.8)],[4.4,4.8,5.2,5.8,6.4,6.6],(124,116,102))
    anti([(14943.5,24.4),(14951,24.1),(14959,23.8),(14967,23.6),(14974,23.4)],[9.6,8.2,6.6,5.4],(112,74,62)); anti([(14974,21.7),(15010,21.8),(15050,21.9),(15092,22.4)],[4.6,4.5,4.6],(92,90,78)); anti([(17657,22.2),(17680,21.8),(17720,21.6),(17758,21.6)],[4.4,4.7,4.8,5.],(110,74,64)); anti([(17758,21.6),(17780,21.7),(17803,21.6)],[5.1,5.1],(98,90,80))
    # mur de béton de la tranchée, à droite puis à gauche ; tête de la couverture
    k0=len(S.P); ruban(S,[(17803,18.9),(17850,18.6),(17900,18.35),(17943,18.2)],lambda s:yS(s)-.8,lambda s:yS(s)+float(np.interp(s,(17803,17850,17880,17912,17943),(2.4,3.3,4.6,6.6,7.0))),(150,146,136)); lot(17850,k0)
    k0=len(S.P); top=27.0; e0=17942.
    for l0,l1 in((-20.6,18.4),): 
        ruban(S,[(e0,l0),(e0,l1)],lambda s:top-1.9,lambda s:top+.15,(118,104,88),'nervure',cote=0 or -1); a,b=Wsl(e0,l0),Wsl(e0,l1)
    for (l0,l1) in((-20.6,-1.9),(-.6,18.4)):   # fond noir des deux tubes, éclairage au loin
        p,q,r,t=Wsl(e0+34,l0),Wsl(e0+34,l1),Wsl(e0,l1),Wsl(e0,l0); yb=yS(17900)-.6; vers=Wsl(e0-10,(l0+l1)/2)-Wsl(e0,(l0+l1)/2)
        monde(S,[pt3(p,yb),pt3(q,yb),pt3(q,top),pt3(p,top)],(10,10,11),'sombre',(vers[0],0,vers[1])); monde(S,[pt3(t,yb+.3),pt3(r,yb+.3),pt3(q,yb+.3),pt3(p,yb+.3)],(34,33,32),'peint',(0,1,0)); monde(S,[pt3(t,top-1.6),pt3(r,top-1.6),pt3(q,top-1.6),pt3(p,top-1.6)],(46,44,41),'beton',(0,-1,0))
        for w0,w1 in((t,p),(r,q)): c_=(Wsl(e0+15,(l0+l1)/2)-w0); monde(S,[pt3(w0,yb),pt3(w1,yb),pt3(w1,top),pt3(w0,top)],(58,55,50),'beton',(c_[0],0,c_[1]))
    P_=[Wsl(*p) for p in((e0,-21),(e0,19),(e0+60,19),(e0+60,-21))]; monde(S,[pt3(p,top+.1) for p in P_],(150,136,112),'enduit',(0,1,0)); E.append((np.array(P_),19,8)); lot(17890,k0)
    # soutènements : la chaussée principale domine la rue et l'avenue
    for a,b in((16946,17302),(17404,17600)):
        for s in np.arange(a,b,40.): k0=len(S.P); e=min(b,s+40); ruban(S,[(q,br(q)+.52) for q in np.r_[np.arange(s,e,8.),e]],lambda q:min(yS(q)-.3,float(QM.alt(q,17)) -.6),lambda q:yS(q)+.1,(150,144,132),cote=1); lot((s+e)/2,k0)
    # trémie du milieu : murs et tête
    k0=len(S.P); MD=RV.MD; MG=RV.MG
    ruban(S,[(q,RV.I(MD,q)+.7) for q in np.arange(14866,15010,8.)],lambda q:HM[int(q)]-.5,lambda q:max(HM[int(q)]+.2,yS(q)+.3-max(0,(q-14980)/30)),(156,150,138),cote=-1)
    ruban(S,[(q,RV.I(MG,q)-.8) for q in np.r_[14855.5,14862,14870,np.arange(14880,15010,8.)]],lambda q:HM[int(q)]-.5,lambda q:max(HM[int(q)]+.2,yN(q)+.5-max(0,(q-14960)/40)),(156,150,138),cote=1)
    a,b=(14855.2,-7.6),(14868.5,-.9); y0=float(HM[14860]); ruban(S,[a,b],lambda q:y0+4.7,lambda q:33.9,(150,144,132),cote=-1); A_,B_=Wsl(*a),Wsl(*b); v=Wsl(14870,-8)-(A_+B_)/2; monde(S,[pt3(A_-v*.3,y0-.4),pt3(B_-v*.3,y0-.4),pt3(B_-v*.3,y0+4.9),pt3(A_-v*.3,y0+4.9)],(9,9,10),'sombre',(v[0],0,v[1])); lot(14870,k0)
    # mur entre la route de l'aire de Bron (en bas) et la bretelle (en haut)
    k0=len(S.P); ruban(S,[(15793,25.4),(15800,25.7),(15812,25.7),(15848,25.75),(15886,25.4)],lambda q:float(QM.alt(q,21))-.5,lambda q:float(QM.alt(q,29))+.12,(160,154,142)); a,b=(15784,22.2),(15797,25.8); y0=float(QM.alt(15796,21)); ruban(S,[a,b],lambda q:y0+4.4,lambda q:float(QM.alt(15796,29))+.1,(152,146,134),cote=-1); A_,B_=Wsl(*a),Wsl(*b); v=Wsl(15800,20)-(A_+B_)/2; monde(S,[pt3(A_-v*.3,y0-.4),pt3(B_-v*.3,y0-.4),pt3(B_-v*.3,y0+4.6),pt3(A_-v*.3,y0+4.6)],(9,9,10),'sombre',(v[0],0,v[1])); lot(15820,k0)
    # ---- ponts de la D383
    for a,b in((14530,14600),(14736,14838),(15547,15613),(17303,17403)):
        k0=len(S.P); r=range(a,b+1,4); tablier(S,PD.a7(T_,a,b,'S'),[yS(s)-.12 for s in r],1.35,cor=.05,rail=None,dessus=0)
        n0,n1=a,b
        if a==14530: n0,n1=14556,14600
        if a==14736: n1=14806
        tablier(S,PD.a7(T_,n0,n1,'N'),[yN(s)-.12 for s in range(n0,n1+1,4)],1.35,cor=.05,rail=None,dessus=0)
        if a==15547: kk=np.arange(a,b+.1,2.); tablier(S,[PD._sl(zip(kk,RV.I(MG,kk)-1.)),PD._sl(zip(kk,RV.I(MD,kk)+.8))],[HM[int(s)]-.12 for s in r],1.2,cor=.05,rail=None,dessus=0)
        for l0,l1,y in((.8,13,yS),(None,None,yN)):
            for s in(a+.6,b-.6)+tuple(a+(b-a)*k/3 for k in(1,2)):
                if l0 is None: u0,u1=float(T_['NO'][int(s)])-1.5,float(T_['NI'][int(s)])+.8
                else: u0,u1=l0,l1
                if u1-u0<3 or l0 is None and not n0<=s<=n1: continue
                if s in(a+.6,b-.6): culee(S,Wsl(s,u0-1.),Wsl(s,u1+1.2),y(s)-1.2)
                else: [pile(S,*Wsl(s,l),(np.array(Wsl(s,l+1))-np.array(Wsl(s,l))),y(s)-1.3,(.45,.4),.6) for l in np.linspace(u0+1.5,u1-1.5,3)]
        lot((a+b)/2,k0)
    # bretelle A43 au-dessus de la rue
    k0=len(S.P); kk=np.arange(14524,14578,2.); tablier(S,[PD._sl([(s,QM._gl(s)+.9) for s in kk]),PD._sl([(s,min(62,QM._gr(s)-1.)) for s in kk])],[34.2]*9,1.2,cor=.1,rail='gliss',dessus=0); [pile(S,*Wsl(s,l),np.array([1.,0]),32.9,(.4,.4),.55) for s,l in((14541,41),(14545,44.5))]; lot(14550,k0)
    # pont en arc de la route de Lyon
    k0=len(S.P); n=16; E_=PD.v7(); A,B=resample(E_[0],n),resample(E_[1],n); tp=np.full(n+1,43.95); tablier(S,E_,tp,.75,cor=.12,rail='garde',lignes=((.5,.12,1),))
    lat=np.linspace(0,1,n+1); la=np.interp(lat,[0,1],[-26,54]); m_=lambda l,t: np.array([np.interp(l,la,Q[:,k]) for Q in(A,B) for k in(0,1)]).reshape(2,2)
    ar=lambda l: 36.6+(42.7-36.6)*(1-((l-4.5)/18.5)**2)
    for t0,t1 in((.06,.3),(.7,.94)):
        L_a=np.linspace(-14,23,19)
        for p,q in zip(L_a[:-1],L_a[1:]):
            P0,P1=m_(p,0),m_(q,0); a0,a1,b0,b1=[P_[0]*(1-t)+P_[1]*t for P_,t in((P0,t0),(P1,t0),(P0,t1),(P1,t1))]; y0,y1=ar(p),ar(q); ep=lambda l:.75+.5*abs((l-4.5)/18.5)
            v=(P0[1]-P0[0]); v=v/np.hypot(*v); c=(158,146,128)
            for z0,z1,w in((a0,a1,-1),(b0,b1,1)): monde(S,[pt3(z0,y0-ep(p)),pt3(z1,y1-ep(q)),pt3(z1,y1),pt3(z0,y0)],c,'beton',(v[0]*w,0,v[1]*w))
            monde(S,[pt3(a0,y0-ep(p)),pt3(a1,y1-ep(q)),pt3(b1,y1-ep(q)),pt3(b0,y0-ep(p))],sh(c,.7),'beton',(0,-1,0)); monde(S,[pt3(a0,y0),pt3(a1,y1),pt3(b1,y1),pt3(b0,y0)],c,'beton',(0,1,0))
        for l in(-13.5,-10.5,-7.5,16.5,19.5,22.5): P0=m_(l,0); z=P0[0]*(1-(t0+t1)/2)+P0[1]*(t0+t1)/2; yy=ar(l)-.1; rep(S,14300,0); S.seg=(z,S.seg[1],S.seg[2]); S.g=0; S.box(-.22,.22,yy,43.3,-.3,.3,(158,146,128),'beton'); S.seg=None
    culee(S,A[2],B[2],43.2); culee(S,A[-4],B[-4],43.2); lot(14300,k0)
    # passerelle piétonne
    k0=len(S.P); E_=PD.v8(); tablier(S,E_,[37.35]*9,1.05,cor=.1,rail='garde')
    for l in(-33.5,-18.6,-1.9): pile(S,*Wsl(14971.7,l),np.array(Wsl(14972.7,l))-np.array(Wsl(14971.7,l)),36.4,(.45,.35),.6)
    lot(14965,k0)
    # panneaux indicateurs d'azur à double chevron, extérieur du virage : dans lyon-bron.js
    PY=[]
    # sol de secours sous le décor : grille à la couleur de l'orthophoto, juste sous le terrain net
    from ortho import sample
    pas=10.
    for c in range(141,179):
        for l0,l1 in((-240,-26),(30,240)):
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
