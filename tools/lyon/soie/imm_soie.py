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
GRB=dict(fac=barre,mur=(150,146,138),et=2.9,pas=2.6,w=1.9,w2=1.9,toit='plat',ctoit=(150,146,138),tech=3,fond=0)
L_={65:(T16(mur=(232,230,222)),None),86:(T16(mur=(232,230,222)),None),91:(T16(mur=(228,224,214)),None),34:(T16(mur=(222,214,198)),None),92:(T16(mur=(224,216,200)),None),116:(T16(mur=(214,206,190)),None),123:(T16(mur=(214,206,190)),None),
 136:(GRB,None),137:(T16(mur=(226,214,188)),None),141:(dict(fac=etages,mur=(222,222,218),et=3.6,toit='plat',ctoit=(196,196,190),tech=2),None),148:(T16(mur=(236,236,232)),None),149:(T16(mur=(236,236,232)),None),150:(T16(mur=(226,218,204)),None),
 140:(dict(fac=tole,mur=(232,234,234),tr=8,toit='plat',ctoit=(222,226,228),tech=4),None),739:(dict(fac=garage,mur=(226,228,226),toit='plat',ctoit=(210,212,210)),None),740:(dict(fac=etages,mur=(214,216,214),et=3.6,toit='plat',ctoit=(196,198,196),tech=3),None),737:(T16(mur=(230,222,208)),None)}
SAUT={8} if 0 else set()
def auto(i,o):
    if i in SAUT or min(abs(v) for v in o['l'])>(165 if (o['h'] or 0)>=12 and max(o['l'])>0 and max(o['s'])>17900 else 104): return None
    A=Pg(o['c']).area; h=o['h'] or 0; R=random.Random(i*13)
    if A<34: return None
    if A<340 and h<10.5: return (dict(fac=barre,mur=R.choice(ENDS),et=2.8,pas=3.6,w=1.15,w2=.95,fond=0,**dict(TU,ctoit=R.choice(((170,100,78),(158,92,72),(182,116,90))))),max(3.1,min(h or 5,8.5)))
    if h>=9.5: return (dict(fac=barre,mur=R.choice(((222,216,204),(228,226,218),(212,206,194))),et=2.85,pas=3.1,toit='plat',ctoit=(150,146,138),tech=2,fond=0),h)
    return (dict(fac=garage if h<7 and A<900 else tole,mur=R.choice(((206,204,196),(196,200,200),(214,206,192))),toit='plat',ctoit=(150,148,142)),max(3.2,h or 4))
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
    S=Bati(); M={}; E=[]; PREM,DERN=179,209
    def lot(s0,k0): [M.setdefault(int(np.clip(s0//100,PREM,DERN)),[]).append(j) for j in range(k0,len(S.P))]
    nb=0
    for i,o in enumerate(BL):
        q=L_.get(i) or auto(i,o)
        if not q or max(o['s'])<17990 and min(o['s'])<17900: continue
        if i in(4,3,5,9,12,13,19,20,17,14): continue      # édicules sur la dalle, cachés par les murs
        st,H=q; k0=len(S.P); cote=1 if np.mean(o['l'])>0 else -1; h=H or max(3.2,Hb(o,60))
        if st['fac'] is garage: h=max(4.2,h)
        try: P,g,_=batir2(S,o,dict(st),h,cote)
        except Exception as e: print('KO',i,e); continue
        E.append((P,g,h)); lot(float(np.mean(o['s'])),k0); nb+=1
    print(nb,'bâtiments')
    yS=lambda s:float(T_['hS'][int(s)]); yN=lambda s:float(T_['hN'][int(s)]); br=lambda s:float(T_['BR'][int(s)]); no=lambda s:float(T_['NO'][int(s)]); N_=np.load(D+'nappe.npz'); ny=N_['y']
    B1,B2,B3=(150,146,136),(134,130,120),(166,160,148)
    def mur(L,y0,y1,c=B1,f='beton',cote=-1,pas=8.,tr=40.):
        "ruban découpé par tronçons du jeu"
        L=[tuple(map(float,q)) for q in L]; a,b=L[0][0],L[-1][0]
        for s in np.arange(a,b,tr): e=min(b,s+tr); k0=len(S.P); q=[(x,float(np.interp(x,[p[0] for p in L],[p[1] for p in L]))) for x in np.unique(np.r_[s,[p[0] for p in L if s<p[0]<e],e])]; ruban(S,q,y0,y1,c,f,cote,pas); lot((s+e)/2,k0)
    I=lambda P: (lambda s: float(np.interp(s,[p[0] for p in P],[p[1] for p in P])))
    # ---- tranchée couverte : murs nervurés, poteaux au milieu, dalle à poutres, éclairage
    top=I([(17942,25.4),(17975,24.1),(17990,23.0),(18035,21.8),(18125,21.2),(18138,21.0)]); fin=lambda l: 18158+(l+20.9)*.34
    bas=lambda s:top(s)-.55
    WR=[(17942,18.35),(18060,18.6),(18120,19.2),(18150,20.6),(18172,22.6)]; WL=[(17942,-20.6),(18100,-20.8),(18158,-21.6)]; wr,wl=I(WR),I(WL)
    def sous(s): return top(s)-.5 if s<18138 else 18.3
    mur(WR,lambda s:yS(s)-.6,lambda s:sous(s)+.05,(118,112,100),'nervure',-1); mur(WL,lambda s:yN(s)-.6,lambda s:sous(s)+.05,(118,112,100),'nervure',1)
    for s in np.arange(17942.,18138,4.):   # dalle et poutres
        k0=len(S.P); e=min(s+4,18138.); q=lambda x,l,y: pt3(Wsl(x,l),y); vers=Wsl(s-5,0)-Wsl(s,0); v=vers/np.hypot(*vers)
        monde(S,[q(s,wl(s),top(s)-.5),q(e,wl(e),top(e)-.5),q(e,wr(e),top(e)-.5),q(s,wr(s),top(s)-.5)],(44,42,39),'beton',(0,-1,0))
        for x in(s+.6,s+2.6):
            if x+.5>18138: continue
            y=top(x)-1.25; 
            for l0,l1 in((wl(x),-1.3),(-.1,wr(x))):
                monde(S,[q(x,l0,y),q(x,l1,y),q(x,l1,y+.8),q(x,l0,y+.8)],(66,62,56),'beton',(v[0],0,v[1])); monde(S,[q(x,l0,y),q(x,l1,y),q(x+.5,l1,y),q(x+.5,l0,y)],(52,49,45),'beton',(0,-1,0)); monde(S,[q(x+.5,l0,y),q(x+.5,l1,y),q(x+.5,l1,y+.8),q(x+.5,l0,y+.8)],(78,74,66),'beton',(-v[0],0,-v[1]))
        lot(s+1,k0)
    for s in np.arange(17946.,18150,6.4):   # poteaux et chevêtre
        k0=len(S.P); t_=sous(s)-.8; g=min(yS(s),yN(s))-.4
        rep(S,s,-.72); S.g=0; S.box(-.42,.42,g,t_,-.32,.32,(126,120,108),'beton',haut=0,bas=0); S.poly([(-.42,g,-.32),(.42,g,-.32),(.42,t_,-.32),(-.42,t_,-.32)],(0,0,-1),(126,120,108),'beton'); S.seg=None; lot(s,k0)
        if s+6.4<18150:
            k0=len(S.P); a,b=Wsl(s,-.72),Wsl(s+6.4,-.72); y0,y1=t_,sous(s+6.4)-.8; L_=seg(S,a,b); S.g=0
            for d,n_ in((-.45,-1),(.45,1)): S.poly([(0,y0,d),(L_,y1,d),(L_,y1+.8,d),(0,y0+.8,d)],(0,0,n_),(96,91,82),'beton')
            S.poly([(0,y0,-.45),(L_,y1,-.45),(L_,y1,.45),(0,y0,.45)],(0,-1,0),(70,66,60),'beton'); S.seg=None; lot(s,k0)
    for s in np.arange(17952.,18136,12.8):   # luminaires
        k0=len(S.P)
        for l in(-13.2,-6.4,5.2,12.6): rep(S,s,l); S.g=0; y=top(s)-1.42; S.box(-.5,.5,y,y+.16,-.16,.16,(255,236,190),'peint'); S.poly([(-.5,y,-.16),(.5,y,-.16),(.5,y,.16),(-.5,y,.16)],(0,-1,0),(255,244,214),'peint'); S.seg=None
        lot(s,k0)
    # bandeau d'entrée, dalle vue de dessus
    k0=len(S.P); ruban(S,[(17942,-21),(17942,19)],lambda s:23.9,lambda s:26.2,(132,120,104),'nervure',-1); P_=[Wsl(*p) for p in((17942,-21),(17942,19),(18000,19.),(18000,-21.2))]; monde(S,[pt3(p,y) for p,y in zip(P_,(25.5,25.5,23.2,23.2))],(150,136,112),'enduit',(0,1,0)); P2=[Wsl(*p) for p in((18000,-21.2),(18000,19),(18138,20.4),(18138,-21.4))]; monde(S,[pt3(p,y) for p,y in zip(P2,(23.2,23.2,21.2,21.2))],(146,132,110),'enduit',(0,1,0)); E.append((np.array([P_[0],P_[1],P2[2],P2[3]]),19,8)); lot(17950,k0)
    # pont route et tramway au bout de la tranchée
    k0=len(S.P); tablier(S,[PD._sl([(18137.5,l) for l in(-34,-22,0,20,34)]),PD._sl([(18153.7,-34),(18157.6,-22),(18165,0),(18171.5,20),(18176,34)])],[19.05]*5,1.15,cor=.55,rail='garde'); lot(18150,k0)
    # ---- murs : dans lyon-soie-data.js (tags) ; ici la dalle du pôle Bonnevay et l'arrière des murs hauts
    mur([(18838,28.4),(18866,29)],lambda s:yS(s)+5.,lambda s:16.4,B2)
    mur([(18474,19.55),(18557,19.3),(18580,19.)],lambda s:yS(s)+3.9,lambda s:yS(s)+I([(18474,4.2),(18482,6.2),(18555,6.4),(18580,4.6)])(s)); mur([(18757,24.4),(18764,25.1),(18782,26.3),(18850,26.3),(18872,26.9)],lambda s:yS(s)+4.4,lambda s:yS(s)+I([(18757,6.6),(18782,7.6),(18836,9.6),(18872,8.8)])(s),B3)
    mur([(17902,18.5),(17943,18.45)],lambda s:yS(s)-.6,lambda s:yS(s)+2.8,B1)
    # porte de Cusset : rampe entre deux murs, puis viaduc ; murs hauts à droite (cotes LiDAR)
    import cusset as CU
    mur([(19104,15.55),(19184,15.35)],lambda s:yS(s)-.4,lambda s:float(CU.yc1(s))+I([(19104,.3),(19114,.85),(19184,.95)])(s),B2); mur([(19105,30.75),(19184,30.7)],lambda s:yS(s)-.9,lambda s:float(CU.yc1(s))+.8,B2)
    mur([(18930,37.6),(18950,38.5),(18970,38.1),(19188,37.9)],lambda s:yS(s)-.9,I([(18930,15.5),(18950,15.9),(18985,16.1),(19040,16.5),(19055,16.4),(19070,16.),(19085,15.2),(19100,14.3),(19130,12.3),(19160,10.5),(19188,9.5)]),B2)
    mur([(19056,46.8),(19100,47.2),(19130,47.),(19175,46.9),(19190,46.8),(19205,46.3),(19220,45.8),(19235,44.8),(19250,43.8),(19265,42.8),(19280,41.8),(19295,39.8),(19310,37.8)],lambda s:yS(s)-.9,I([(19056,16.9),(19205,17.1),(19250,16.6),(19280,16.2),(19295,15.6),(19302,14.6),(19310,14.4)]),B3)
    mur([(19319,37),(19325,35.8),(19340,33.8),(19355,31.8),(19370,30.9),(19385,30.2)],lambda s:yS(s)-.9,I([(19319,15.4),(19340,14.9),(19355,14.4),(19370,13.7),(19385,12.6)]),B2)
    mur([(19309,37.95),(19320,36.9)],lambda s:yS(s)-.9,lambda s:13.75,B2)
    k0=len(S.P); a_,b_=Wsl(19183.6,15.4),Wsl(19183.6,30.7); u_=b_-a_; n_=np.array([-u_[1],u_[0]])/np.hypot(*u_); n_=n_ if n_@(Wsl(19190,20)-a_)>0 else -n_; monde(S,[pt3(a_,7.8),pt3(b_,7.8),pt3(b_,12.4),pt3(a_,12.4)],sh(B2,.75),'beton',(n_[0],0,n_[1])); lot(19183,k0)
    n=34; LG=np.array(CU.GA+CU.JO[1:]+CU.GB[1:],float); A_,B_=resample(LG,n),resample(CU.DR,n); W_=lambda p:np.array(Wsl(*p)); ep=1.25; cor=.75
    for i in range(n):
        k0=len(S.P); a0,a1,b0,b1=[W_(p) for p in(A_[i],A_[i+1],B_[i],B_[i+1])]; ya,ya1,yb,yb1=[float(CU.yc1(p[0])) for p in(A_[i],A_[i+1],B_[i],B_[i+1])]
        monde(S,[pt3(a0,ya),pt3(a1,ya1),pt3(b1,yb1),pt3(b0,yb)],ASP,'enduit',(0,1,0)); r=.06; m=lambda p,q,t:p*(1-t)+q*t
        monde(S,[pt3(m(a0,b0,r),ya-ep),pt3(m(a1,b1,r),ya1-ep),pt3(m(a1,b1,1-r),yb1-ep),pt3(m(a0,b0,1-r),yb-ep)],sh(BET,.62),'beton',(0,-1,0))
        for t in((.33,.66) if i<17 else (.5,)):
            if i%2: q0,q1=m(a0,b0,t),m(a0,b0,t)*.35+m(a1,b1,t)*.65; y0,y1=m(ya,yb,t)+.02,m(m(ya,yb,t),m(ya1,yb1,t),.65)+.02; e=(b0-a0)/np.hypot(*(b0-a0))*.08; monde(S,[pt3(q0-e,y0),pt3(q1-e,y1),pt3(q1+e,y1),pt3(q0+e,y0)],(224,224,218),'peint',(0,1,0))
        joint=19247<(A_[i][0]+A_[i+1][0])/2<19277 and i>8
        for p0,p1,y0,y1,q0,q1,bord_ in((a0,a1,ya,ya1,m(a0,b0,r),m(a1,b1,r),not joint),(b0,b1,yb,yb1,m(a0,b0,1-r),m(a1,b1,1-r),1)):
            o=p0-q0; o=o/np.hypot(*o); n3=(o[0],0,o[1]); h_=cor if bord_ else 0
            if bord_:
                monde(S,[pt3(p0,y0+h_),pt3(p1,y1+h_),pt3(p1,y1-.45),pt3(p0,y0-.45)],sh(BET,1.05),'beton',n3); e=-o*.4
                monde(S,[pt3(p0,y0+h_),pt3(p1,y1+h_),pt3(p1+e,y1+h_),pt3(p0+e,y0+h_)],sh(BET,1.1),'beton',(0,1,0)); monde(S,[pt3(p0+e,y0+h_),pt3(p1+e,y1+h_),pt3(p1+e,y1),pt3(p0+e,y0)],BET,'beton',(-n3[0],0,-n3[2]))
            monde(S,[pt3(p0,y0-.45),pt3(p1,y1-.45),pt3(q1,y1-.62),pt3(q0,y0-.62)],sh(BET,.7),'beton',(0,-1,0)); monde(S,[pt3(q0,y0-.62),pt3(q1,y1-.62),pt3(q1,y1-ep),pt3(q0,y0-ep)],sh(BET,.9),'beton',n3)
        lot(A_[i][0],k0)
    for s_,l_ in((19212,20.5),(19212,26.5),(19246,20.2),(19246,26.8),(19280,24.6),(19299,28.6)):
        k0=len(S.P); u_=np.array(Wsl(s_,l_+1))-np.array(Wsl(s_,l_)); pile(S,*Wsl(s_,l_),u_,float(CU.yc1(s_))-ep+.05,(1.5,.45) if s_<19290 else (.6,.45),2.1 if s_<19290 else .8); lot(s_,k0)
    # écrans antibruit de béton plissé, en face
    def plis(L,H,cc,p=2.4,z=.34):
        L=np.array(L,float); n=int((L[-1,0]-L[0,0])/p); T=np.linspace(L[0,0],L[-1,0],n+1); R=random.Random(int(L[0,0]))
        for i in range(n):
            k0=len(S.P); a,b=T[i],T[i+1]; la,lb=[float(np.interp(q,*L.T)) for q in(a,b)]; za,zb=((z,-z) if i%2 else (-z,z)); g=float(min(ysl(a,la),ysl(b,lb)))-.5; h=float(np.interp((a+b)/2,np.linspace(L[0,0],L[-1,0],len(H)),H)); A_,B_=Wsl(a,la+za),Wsl(b,lb+zb); u=B_-A_; nn=np.array([-u[1],u[0]])/np.hypot(*u); nn=nn if nn@(Wsl(a,la+5)-A_)>0 else -nn; c=sh(cc[i//9%len(cc)],R.choice((.93,1.,1.05)))
            for sg,q in((1,1),(-1,.85)): monde(S,[pt3(A_,g),pt3(B_,g),pt3(B_,g+.5+h),pt3(A_,g+.5+h)],sh(c,q),'beton',(nn[0]*sg,0,nn[1]*sg))
            lot(a,k0)
    plis([(19870,-18.8),(19950,-19.3),(20060,-20.6),(20120,-22.6)],[2.8,3.],((168,124,72),(176,140,92),(150,150,140))); plis([(20120,-22.6),(20260,-23.2),(20440,-22.6)],[2.8,2.8],((128,134,128),(118,138,132),(140,138,130)))
    plis([(20440,-23),(20570,-23)],[2.6,2.6],((150,150,142),)); plis([(20570,-23),(20584,-20),(20596,-16.6)],[3.,3.6],((150,150,142),),p=1.8); plis([(20596,-16.6),(20700,-16),(20800,-16),(20900,-17.4),(21000,-18.9),(21100,-20.9)],[3.8,4.2,4.2],((146,146,138),(140,142,136),(120,150,138),(146,146,138)))
    # ---- ponts au-dessus de la route : cotes lues sur le photomaillage
    TOP=dict(V10=[17.5]*13,V11=[17.7,17.8,17.9,18.,18.1,18.1,18.],V12=[16.5,17.1,17.5,17.8,17.9,18.,17.9],V13=[17.3,17.3,17.4,17.5,17.6],V14=[20.2,19.6,18.6,17.9,17.8,17.8,17.8],V15=[14.55,14.6,14.6,14.7,14.9],V16=[17.6,18.8,20.2,21.5,22.4,22.7],V17=[13.9,14.5,15.,15.2,15.2,15.2],V18=[13.95,14.2,14.25,14.2,13.9,13.6])
    APP=dict(V10=[(18479,-1.),(18471,18.8),(18489,-22)],V11=[(18531,-1),(18550,-1)][:1],V12=[(18569,-.9),(18585,-17.5)],V13=[(18771,-.9)],V14=[(18884,-1.),(18858,14.4)],V15=[(18915,-.9),(18919,14.4),(18925,27.5)],V16=[(19208,-.9),(19203,16)],V17=[(19284,-.9),(19279,17.2)],V18=[(19339,-.9),(19349,15.4)])
    for k,(A,B) in PD.NV.items():
        k0=len(S.P); ep={'V16':.8,'V14':1.35}.get(k,1.25); tablier(S,PD.nv(k),TOP[k],ep,cor=.75 if k!='V16' else .95,rail='garde' if k in('V11','V13') else None,lignes=() if k in('V14','V16') else ((.5,.14,1),))
        A_,B_=np.array(A,float),np.array(B,float); mi=(resample(A_,12)+resample(B_,12))/2; m0=float(np.mean(mi[:,0]))
        for s,l in APP[k]:
            j=np.hypot(mi[:,0]-s,(mi[:,1]-l)).argmin(); y=float(np.interp(j/12,np.linspace(0,1,len(TOP[k])),TOP[k]))-ep+.05; u=np.array(Wsl(s+1,l))-np.array(Wsl(s,l))
            for ds in((-3.2,0,3.2) if k in('V11','V13','V18') else (0,)) if k!='V16' else (0,): pile(S,*Wsl(s+ds,l+ds*.0),u,y,(.75,.42) if k not in('V16','V15') else (.45,.35),.85 if k not in('V16','V15') else .5)
        lot(m0,k0)
    # culées de droite des ponts-routes
    # portillons, murets bas : dans lyon-soie.js
    PY=[]
    # canal de Jonage, en contrebas à droite : plan d'eau à sa cote réelle
    import mapbox_earcut as ec; from shapely.geometry import shape; import shapely
    for f_ in json.load(open(D+'eau.json')):
        g_=shape(f_['geometry'])
        for pg_ in(g_.geoms if hasattr(g_,'geoms') else [g_]):
            p_=Pg([(c[0]-X0,Y0-c[1]) for c in pg_.exterior.coords],[[(c[0]-X0,Y0-c[1]) for c in h.coords] for h in pg_.interiors]).buffer(0)
            for c in range(194,210):
                k_=np.arange(c*100-(200 if c==194 else 0),c*100+101+(500 if c==209 else 0),25.); A_=np.array([Wsl(min(q,21600),18) for q in k_]); B_=np.array([Wsl(min(q,21600),330) for q in k_]); q_=p_.intersection(Pg(np.r_[A_,B_[::-1]]).buffer(0)).simplify(1.)
                for z_ in(q_.geoms if hasattr(q_,'geoms') else [q_]):
                    if z_.geom_type!='Polygon' or z_.area<40: continue
                    pt_=np.array(z_.exterior.coords)[:-1]; en=[len(pt_)]
                    for h in z_.interiors: h=np.array(h.coords)[:-1]; pt_=np.r_[pt_,h]; en.append(len(pt_))
                    I_=ec.triangulate_float64(pt_,np.array(en,np.uint32)).reshape(-1,3)
                    if not len(I_): continue
                    k0=len(S.P); P3=np.c_[pt_[:,0],np.full(len(pt_),.55),pt_[:,1]]; w=I_; ny_=np.cross(P3[w[:,1]]-P3[w[:,0]],P3[w[:,2]]-P3[w[:,0]])[:,1]; w=np.where((ny_<0)[:,None],w[:,::-1],w); S.P.append(P3); S.N.append(np.tile([0,1,0,0],(len(P3),1)).astype(float)); S.C.append(np.c_[np.tile([62,80,76],(len(P3),1)),np.full(len(P3),F['peint']*16+8)]); S.I.append(w+S.k); S.k+=len(P3); M.setdefault(c,[]).append(k0)
    # sol de secours sous le décor : grille à la couleur de l'orthophoto, juste sous le terrain net
    from ortho import sample
    pas=10.
    for c in range(179,210):
        for l0,l1 in((-240,-26),(30,240)):
            s_=np.arange(c*100,c*100+101,pas); l_=np.arange(l0,l1+1,pas); SS,LL=np.meshgrid(s_,l_,indexing='ij'); X,Z,tx,tz=[v.reshape(SS.shape) for v in frame(G,SS.ravel())]; X,Z=X-tz*LL,Z+tx*LL
            q=[(a,b) for a in(-4,-1.3,1.3,4) for b in(-4,-1.3,1.3,4)]; col=np.median([sample(X+a,Z+b,4) for a,b in q],0)[...,::-1]; Y=np.min([val(SPL,(X+a).ravel(),(Z+b).ravel()).reshape(X.shape) for a in(-7,0,7) for b in(-7,0,7)],0)-.45
            ok=np.isfinite(Y)&(Y>-20)&(col.sum(-1)>30); n0=S.k; k0=len(S.P); m=SS.size; idx=np.arange(m).reshape(SS.shape); a,b,c_,d=[v.ravel() for v in(idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:])]; g=ok.ravel(); g=g[a]&g[b]&g[c_]&g[d]
            if not g.any(): continue
            T_i=np.r_[np.c_[a,b,c_][g],np.c_[a,c_,d][g]]; Pq=np.c_[X.ravel(),np.nan_to_num(Y.ravel(),nan=0),Z.ravel()]; Pq[~ok.ravel()]=Pq[ok.ravel()][0]; w=T_i[0]; ny=np.cross(Pq[w[1]]-Pq[w[0]],Pq[w[2]]-Pq[w[0]])[1]; T_i=T_i if ny>0 else T_i[:,::-1]
            S.P.append(Pq); S.N.append(np.tile([0,1,0,0],(m,1)).astype(float)); S.C.append(np.c_[np.clip(col.reshape(-1,3)*(.66,.63,.58),0,255),np.full(m,F['peint']*16+8)]); S.I.append(T_i+S.k); S.k+=m; M.setdefault(c,[]).append(len(S.P)-1)
    pickle.dump(E,open(D+'rue.pkl','wb')); tot=0
    import glob; [os.remove(f) for f in glob.glob(OUT+'i[0-9]*.bin')]
    for c,J in sorted(M.items()):
        v=np.concatenate([S.P[j] for j in J]);n=np.concatenate([S.N[j] for j in J]);col=np.concatenate([S.C[j] for j in J]); o=0; I=[]
        for j in J: b0=S.I[j].min(); I.append(S.I[j]-b0+o); o+=len(S.P[j])
        i=np.concatenate(I); lo=v.min(0);ex=(v.max(0)-lo).clip(1e-3);nv=len(v);p=np.zeros((nv,4),np.uint16);p[:,:3]=np.round((v-lo)/ex*65535); n3=n[:,:3]*ex; n3/=np.linalg.norm(n3,axis=1,keepdims=True)+1e-12; nn=np.zeros((nv,4),np.int8);nn[:,:3]=np.round(n3*127);nn[:,3]=np.round(np.clip(n[:,3],0,1)*127)
        open(OUT+f'i{c}.bin','wb').write(np.array([nv,i.size],np.uint32).tobytes()+np.r_[lo,ex].astype('<f4').tobytes()+p.tobytes()+nn.tobytes()+col.astype(np.uint8).tobytes()+i.astype(np.uint16 if nv<65536 else np.uint32).tobytes()); tot+=i.size//3; print(c,nv,i.size//3,end=' | ')
    print('\ntotal',tot)
