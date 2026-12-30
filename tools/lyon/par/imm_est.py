# pont du Rhône → Saint-Fons → D383 → Gerland : immeubles, usines, ponts et voies sur leur emprise réelle (BD TOPO, orthophoto)
# allure et matériaux relevés sur photos (Panoramax, Licence Ouverte) ; aucune enseigne
from imm_sud import *
import ponts_def as PD, releve as RV
BET=(196,186,168); ASP=(74,73,72)
def haut(x,z,r=1.6):
    a=[HAUTR[int(round((z+dz-rz)*2)),int(round((x+dx-rx)*2))] for dx in np.arange(-r,r+.1,.5) for dz in np.arange(-r,r+.1,.5)]; return float(np.median(a))
HAUTR=RA['haut']
_box=Bati.box
def boite(S,s0,s1,h0,h1,d0,d1,c,f='pierre',dos=0,bas=1,haut=1,cot=1):
    "pavé fermé aussi à l'arrière quand il est épais (objets vus de tous côtés)"
    _box(S,s0,s1,h0,h1,d0,d1,c,f,dos,bas,haut,cot)
    if d1-d0>.9 or dos: S.poly([(s0,h0,d0),(s1,h0,d0),(s1,h1,d0),(s0,h1,d0)],(0,0,-1),c,f)
Bati.box=boite
def modulaire(S,L,H,st):
    "bureaux préfabriqués sur deux niveaux : bas anthracite, haut gris clair, fenêtres carrées"
    a,b=(78,82,88),(206,208,208); n=max(1,round(L/3)); w=L/n; T=[((i+.5)*w-.6,(i+.5)*w+.6,u,u+1.15) for i in range(n) for u in(1.0,H/2+1.0)] if L>3 else []
    S.mur(0,L,-1.0,H,T,lambda y:a if y<H/2 else b,'nervure')
    for t in T: S.tableau(*t,.08,(230,230,228),'peint'); S.croisee(*t,-.07,(238,238,236),bat=1,trav=())
    for i in range(n+1): x=min(L-.06,max(.06,i*w)); S.box(x-.06,x+.06,0,H,0,.05,(120,122,124),'metal',bas=0,haut=0)
    S.box(0,L,H-.18,H+.1,0,.08,(150,152,152),'metal',cot=0); S.box(0,L,H/2-.1,H/2+.1,0,.06,(150,152,152),'metal',cot=0)
def vitrine(S,L,H,st):
    "hall d'exposition automobile : soubassement clair, mur-rideau de verre sombre, bandeau de tôle noire"
    m=st['mur']; hb=st.get('hb',2.6); tt=st.get('tt',1.7); S.mur(0,L,-1.0,hb,[],st.get('bas',(188,188,184)),'beton'); n=max(1,round(L/2.4)); w=L/n; k=max(1,round((H-tt-hb)/2.2)); e=(H-tt-hb)/k
    if S.v>-.4 and L>5:
        for i in range(n):
            for j in range(k): S.q(i*w,(i+1)*w,hb+j*e,hb+(j+1)*e,-.05,S.R.choice([(40,48,56),(46,54,62),(36,44,52)]),'verre',.31)
        for i in range(n+1): x=min(L-.04,max(.04,i*w)); S.box(x-.04,x+.04,hb,H-tt,-.05,.06,(60,62,64),'metal',bas=0,haut=0)
        for j in range(k+1): S.box(0,L,hb+j*e-.04,hb+j*e+.04,-.05,.06,(60,62,64),'metal',cot=0)
    else: S.mur(0,L,hb,H-tt,[],m,'nervure')
    S.box(0,L,H-tt,H+.3,-.2,.22,m,'metal')
def usine30(S,L,H,st):
    "usine des années 1930 : béton clair, piles, hautes fenêtres à petits carreaux groupées par trois"
    m=st['mur']; n=max(1,round(L/6.5)); w=L/n; T=[]
    if L>5:
        for i in range(n):
            for u,h in((H-4.6,2.6),(H*.42,2.4)): T+=[((i+.5)*w-1.9+k*1.3,(i+.5)*w-.9+k*1.3,u,u+h) for k in range(3)]
    S.mur(0,L,-1.0,H,T,m,'beton')
    for t in T: S.tableau(*t,.2,m,'beton'); S.croisee(*t,-.18,(96,98,96),bat=3,trav=(.25,.5,.75),b=.04)
    for i in range(n+1): x=min(L-.25,max(.25,i*w)); S.box(x-.25,x+.25,0,H,0,.14,sh(m,1.06),'beton',bas=0,haut=0)
    S.box(0,L,H-.6,H+.35,0,.2,sh(m,1.08),'beton',cot=0); S.box(0,L,H*.62,H*.62+.2,0,.1,sh(m,1.05),'beton',cot=0)
def bleu(S,L,H,st):
    S.mur(0,L,-1.0,H,[],(66,150,190),'nervure'); 
    if L>12: S.q(1.5,L-1.5,H*.38,H*.58,.03,(150,152,148),'persienne'); S.box(0,L,H*.6,H*.6+.12,0,.08,(48,112,144),'metal')
    S.box(0,L,H-.25,H+.1,0,.1,(48,112,144),'metal',cot=0)
def halle_mur(S,L,H,st):
    "long bâtiment bas adossé au mur, tuiles rouges"
    S.mur(0,L,-1.0,H,[],(176,166,150),'enduit'); [S.box(x,x+1.6,0,2.2,0,.04,(110,104,96),'bois') for x in np.arange(4,L-4,9.)] if S.v<0 else None
PF=dict(HG,mur=(186,186,180),toit='fibro',ctoit=(170,166,158))
BE=dict(fac=bureau,mur=(222,218,206),et=3.0,hs=1.0,hb=1.7,men=(236,234,228))
LISTE=[(6,dict(HG,mur=(140,156,172),toit='fibro',ctoit=(150,150,146),jour=1),6.3),(7,dict(BE,mur=(232,230,222)),6.4),(8,dict(BE,mur=(206,196,176),et=3.1),6.5),(9,dict(fac=bureau,mur=(208,184,150),et=3.6,hs=1.6,hb=2.2,men=(240,236,226)),8.6),(10,dict(HG,mur=(170,168,162),toit='fibro'),5),(11,dict(HG,mur=(226,226,222),ctoit=(232,232,228),porte=0),4.6),(12,dict(HG,mur=(226,226,222),ctoit=(232,232,228),porte=0),4.2),
 (13,dict(HG,mur=(218,182,176),toit='fibro',ctoit=(158,84,80),dep=12,ht=1.6,cp=(176,70,72),pp=20),5.6),(14,dict(HG,mur=(196,170,120),fm='bois',toit='fibro',ctoit=(160,120,86),dep=2,ht=.5,porte=0),4.4),(15,dict(fac=modulaire,mur=(206,208,208),toit='plat',ctoit=(196,196,192)),6.4),(16,dict(BE,mur=(232,232,228)),3.9),(17,dict(fac=bureau,mur=(232,226,212),et=4.2,hs=1.0,hb=2.5,men=(150,52,50),verre=(40,44,50)),9.4),(18,dict(HG,mur=(210,200,184),jour=1),6),(19,dict(BE,mur=(224,206,190)),3.6),
 (20,dict(HG,mur=(182,188,190),toit='plat',ctoit=(96,98,100)),10),(21,dict(HG,mur=(184,192,194),toit='plat',ctoit=(96,98,100),pp=22),11.2),(22,dict(BE,mur=(214,200,176)),9.4),(23,dict(BE,mur=(214,206,190)),2.8),(24,dict(HG,mur=(150,154,152),toit='plat',porte=0),7.4),(26,dict(HG,mur=(228,228,222),fm='beton',toit='plat',ctoit=(170,168,160),porte=0),7.4),
 (27,dict(fac=halle_mur,mur=(176,150,130),toit='tuile',dep=4,ht=2,ctoit=(150,82,66)),4.4),(28,dict(HG,mur=(232,232,230),porte=0,toit='plat',ctoit=(226,226,222)),3),(29,dict(HG,mur=(206,186,164),fm='beton',toit='plat',ctoit=(176,188,204)),5.7),(30,dict(HG,mur=(196,198,196),toit='plat',porte=0),4.4),(31,dict(HG,mur=(206,206,200),porte=0,toit='plat'),2.6),(32,dict(HG,mur=(120,130,128),porte=0,toit='plat'),2.4),(33,dict(fac=usine30,mur=(214,200,178),toit='plat',ctoit=(170,150,128)),15.2),
 (34,dict(HG,mur=(228,228,226),porte=0,ctoit=(230,230,228),dep=2,ht=.6),2.8),(36,dict(HG,mur=(196,180,156),fm='beton',toit='plat',ctoit=(206,196,176),jour=1),21),(37,dict(HG,mur=(190,176,154),fm='beton',toit='plat',porte=0),6),(38,dict(HG,mur=(206,198,184),toit='plat',ctoit=(214,208,196)),8.1),(39,dict(HG,mur=(178,150,146),toit='fibro',ctoit=(176,130,130),dep=4,ht=1),3.4),(40,dict(HG,mur=(150,132,120),toit='fibro',ctoit=(146,96,82),dep=4,ht=1.1),4.2),(41,dict(HG,mur=(214,210,200),toit='plat',ctoit=(222,218,208)),5.2),
 (42,dict(HG,mur=(196,186,164),toit='fibro',ctoit=(206,196,176),dep=2,ht=.6,porte=0),2.6),(43,dict(HG,mur=(130,112,104),toit='fibro',dep=3,ht=.8,porte=0),2.8),(44,PF,5.6),(45,dict(PF,mur=(150,160,168)),3.8),(46,PF,4.7),(47,PF,6),(48,PF,4.5),(50,dict(BE,mur=(180,170,156)),5.8),(51,dict(fac=vitrine,mur=(44,46,50),bas=(214,212,204),toit='plat',ctoit=(88,90,94)),7.1),(52,dict(HG,mur=(150,154,160),toit='plat',ctoit=(96,98,102)),7.1),(53,dict(HG,mur=(204,198,184),toit='fibro',ctoit=(190,186,176),dep=12,ht=1.4),9),(54,dict(HG,mur=(196,196,192),toit='plat',ctoit=(110,112,116),porte=0),8),
 (56,dict(HG,mur=(206,206,202),toit='zinc',ctoit=(206,208,206),dep=7,ht=1.2),6.2),(57,dict(PF,porte=0),3.4),(58,dict(HG,mur=(70,76,86),toit='fibro',ctoit=(150,64,62),dep=9,ht=1.4),6.1),(61,dict(fac=vitrine,mur=(104,106,110),bas=(96,98,102),toit='plat',ctoit=(118,122,126),hb=4.6),12.5),(62,dict(HG,mur=(120,122,126),toit='plat',ctoit=(112,116,120),jour=1,porte=0),16),(63,dict(HG,mur=(120,122,126),toit='plat',porte=0),8),(64,dict(fac=vitrine,mur=(214,214,210),bas=(206,206,202),toit='plat',ctoit=(150,152,152)),12)]
def pt3(p,y): return (p[0],y,p[1])
def monde(S,V,c,f,n): S.g=0.; face(S,V,c,f,n)
def resample(P,n):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; t=np.linspace(0,d[-1],n+1); return np.c_[np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])]
def tablier(S,E,top,ep,cor=.32,lignes=(),milieu=0,rail='gliss',dessus=1,c=BET,poutres=0):
    "tablier de béton entre deux rives ; top : cotes le long de l'ouvrage"
    L=max(np.hypot(*np.diff(np.array(e),axis=0).T).sum() for e in E); n=max(2,int(L/5)); A,B=resample(E[0],n),resample(E[1],n); Y=np.interp(np.linspace(0,1,n+1),np.linspace(0,1,len(top)),top); m=lambda i,t:A[i]*(1-t)+B[i]*t; ce=(A.mean(0)+B.mean(0))/2
    W=float(np.hypot(*(B-A).T).mean()); r=.9/W
    for i in range(n):
        y0,y1=Y[i],Y[i+1]; lat=B[i]-A[i]; lat=lat/np.linalg.norm(lat)
        if dessus: monde(S,[pt3(A[i],y0),pt3(A[i+1],y1),pt3(B[i+1],y1),pt3(B[i],y0)],ASP,'enduit',(0,1,0))
        monde(S,[pt3(m(i,r),y0-ep),pt3(m(i+1,r),y1-ep),pt3(m(i+1,1-r),y1-ep),pt3(m(i,1-r),y0-ep)],sh(c,.62),'beton',(0,-1,0))
        for P,Q,g in((A,r,-1),(B,1-r,1)):
            n_=(lat[0]*g,0,lat[1]*g); q0,q1=m(i,Q),m(i+1,Q)
            monde(S,[pt3(P[i],y0+cor),pt3(P[i+1],y1+cor),pt3(P[i+1],y1-.45),pt3(P[i],y0-.45)],sh(c,1.05),'beton',n_)
            monde(S,[pt3(P[i],y0-.45),pt3(P[i+1],y1-.45),pt3(q1,y1-.62),pt3(q0,y0-.62)],sh(c,.7),'beton',(0,-1,0))
            monde(S,[pt3(q0,y0-.62),pt3(q1,y1-.62),pt3(q1,y1-ep),pt3(q0,y0-ep)],sh(c,.9),'beton',n_)
            if dessus:
                e=lat*(-g)*.45; monde(S,[pt3(P[i],y0+cor),pt3(P[i+1],y1+cor),pt3(P[i+1]+e,y1+cor),pt3(P[i]+e,y0+cor)],sh(c,1.1),'beton',(0,1,0)); monde(S,[pt3(P[i]+e,y0+cor),pt3(P[i+1]+e,y1+cor),pt3(P[i+1]+e,y1),pt3(P[i]+e,y0)],c,'beton',(-n_[0],0,-n_[2]))
                if rail:
                    ee=lat*(-g)*.2; o=np.array([0,0]); a3,b3=P[i]+ee,P[i+1]+ee; L_=seg(S,a3,b3); S.g=0
                    for h,w in(((.55,.06),(.85,.06)) if rail=='gliss' else ((.35,.04),(.65,.04),(1.0,.07))): S.poly([(0,y0+cor+h-w,.03),(L_,y1+cor+h-w,.03),(L_,y1+cor+h+w,.03),(0,y0+cor+h+w,.03)],(0,0,1),(166,170,170),'metal'); S.poly([(0,y0+cor+h-w,-.03),(L_,y1+cor+h-w,-.03),(L_,y1+cor+h+w,-.03),(0,y0+cor+h+w,-.03)],(0,0,-1),(150,154,154),'metal'); S.poly([(0,y0+cor+h+w,-.03),(L_,y1+cor+h+w,-.03),(L_,y1+cor+h+w,.03),(0,y0+cor+h+w,.03)],(0,1,0),(180,184,184),'metal')
                    pas=2.5 if rail=='gliss' else .33; H_=.9 if rail=='gliss' else 1.0; k=int(L_/pas)+1
                    for j in range(k): x=min(L_-.05,j*pas); y=y0+(y1-y0)*x/L_; w=.05 if rail=='gliss' else .018; S.box(x-w,x+w,y+cor-.05,y+cor+H_,-.03,.03,(156,160,160),'metal',bas=0,haut=0)
                    S.seg=None
        for t,w,pl in lignes:
            if pl and i%2: continue
            a,b=m(i,t),m(i+1,t); e=lat*w/2; b=b if not pl else a+(b-a)*.6; monde(S,[pt3(a-e,y0+.02),pt3(b-e,y1+.02),pt3(b+e,y1+.02),pt3(a+e,y0+.02)],(224,224,218),'peint',(0,1,0))
        if milieu:
            L_=seg(S,m(i,milieu),m(i+1,milieu)); S.g=0; [S.poly([(0,y0,g*.28),(L_,y1,g*.28),(L_,y1+.8,g*.1),(0,y0+.8,g*.1)],(0,.2,g),c,'beton') for g in(-1,1)]; S.poly([(0,y0+.8,-.1),(L_,y1+.8,-.1),(L_,y1+.8,.1),(0,y0+.8,.1)],(0,1,0),sh(c,1.1),'beton'); S.seg=None
    for i,s_ in((0,-1),(n,1)):   # abouts
        d=(A[min(n,i+1)]-A[max(0,i-1)]); d=d/np.linalg.norm(d)*s_; monde(S,[pt3(A[i],Y[i]-.45),pt3(m(i,r),Y[i]-ep),pt3(m(i,1-r),Y[i]-ep),pt3(B[i],Y[i]-.45)],sh(c,.8),'beton',(d[0],0,d[1]))
def pile(S,x,z,u,y1,w=(.55,.45),haut_=None,c=BET):
    "pile évasée vers le haut ; u : direction du grand côté"
    g=float(val(SPL,np.array([x]),np.array([z]))[0]); u=np.array(u,float); u/=np.linalg.norm(u); S.seg=(np.array([x,z]),u,np.array([-u[1],u[0]])); S.g=0; a,b=w; k=haut_ or a*1.7; g-=.6
    for s_ in(-1,1): S.poly([(-a,g,s_*b),(a,g,s_*b),(k,y1,s_*b),(-k,y1,s_*b)],(0,0,s_),c,'beton'); S.poly([(s_*a,g,-b),(s_*a,g,b),(s_*k,y1,b),(s_*k,y1,-b)],(s_,0,0),sh(c,.9),'beton')
    S.seg=None
def culee(S,a,b,y,c=BET,e=0):
    "mur de culée entre deux points du plan, jusqu'à la cote y"
    L_=seg(S,np.array(a),np.array(b)); S.g=0; ga=float(min(val(SPL,np.array([p[0]]),np.array([p[1]]))[0] for p in(a,b)))-1.5
    for d,n_ in((-.35,-1),(.35,1)): S.poly([(0,ga,d),(L_,ga,d),(L_,y,d),(0,y,d)],(0,0,n_),sh(c,.92),'beton')
    S.seg=None
def pylone_tube(S,s,l,h,a=.0,c=(168,176,180)):
    rep(S,s,l,a); n=8
    for i in range(n): r0,r1=1.0-.8*i/n,1.0-.8*(i+1)/n; S.cyl(0,h*i/n-(.5 if i==0 else 0),h*(i+1)/n,0,(r0+r1)/2,c,'metal',12)
    o=[]
    for y,w in((h*.70,6.2),(h*.82,7.2),(h*.94,5.4)):
        for e in(-1,1): poutre(S,(0,y,0),(0,y+1.3,e*w),.32,c); [S.cyl(0,y+1.2-1.6,y+1.2,e*w*q,.09,(110,150,140),'verre',6) for q in(.97,)]
        o.append((s,l,a,y-.3,w))
    S.seg=None; return o
def chateau(S):
    "château d'eau sphérique blanc de l'usine"
    rep(S,9101.5,20.8); c=(228,230,230); H=25.4; R=3.6; pr=[(0,2.3),(1.2,1.55),(3,1.05),(5,.95),(H-R*1.75,.95),(H-R*1.35,1.5),(H-R*1.1,2.3)]
    m=20
    ph=np.linspace(-np.pi/2+.62,np.pi/2,11); pr+= [(H-R+R*np.sin(p),R*np.cos(p)) for p in ph]
    for (y0,r0),(y1,r1) in zip(pr[:-1],pr[1:]):
        for i in range(m):
            a,b=[2*np.pi*(i+k)/m for k in(0,1)]; q=[(r0*np.cos(a),y0,r0*np.sin(a)),(r0*np.cos(b),y0,r0*np.sin(b)),(r1*np.cos(b),y1,r1*np.sin(b)),(r1*np.cos(a),y1,r1*np.sin(a))]; mm=(a+b)/2; dy=(r0-r1)/(abs(y1-y0)+1e-6)*np.sign(y1-y0+1e-9)
            if r1<.05: q=q[:3]
            S.poly(q,(np.cos(mm),np.clip(dy,-3,3),np.sin(mm)),c,'peint')
    S.box(-.9,.9,0,2.1,2.0,2.35,(150,154,156),'metal'); S.seg=None
def saintfons(S):
    "ateliers chimiques : structures d'acier, colonnes, racks et réservoirs relevés sur l'orthophoto"
    ve=(96,120,112); charpente(S,8531,78,4,4,5,3.4,4.2,c=ve,app=1); rep(S,8530,77); S.poly([(-1,21.6,-1),(15,22.4,-1),(15,22.4,16),(-1,21.6,16)],(0,1,0),(110,96,84),'nervure'); S.poly([(-1,21.5,-1),(15,22.3,-1),(15,22.3,16),(-1,21.5,16)],(0,-1,0),(80,72,66),'nervure'); S.seg=None
    rack(S,[(8520,73),(8551,72.4),(8596,77)],7,ve); rep(S,8547,83); [poutre(S,(0,17,z),(34,8,16+z),.5,ve) for z in(0,1.6)]; [poutre(S,(k*4.2,17-k*1.1,k*2),(k*4.2,0,k*2),.3,ve) for k in range(2,8,2)]; S.seg=None
    for s,l,r,h in((8598.5,82,1.6,9),(8598.5,86,1.6,9),(8598.5,78,1.6,9),(8513,73,1.3,8)): cuve(S,s,l,r,h,(206,206,200),16)
    rep(S,8562,104); S.cyl(0,-.5,31,0,.55,(206,206,202),'metal',12); S.seg=None
    # site de Saint-Fons sud
    for s,l in((9058.5,83),(9063,88)): rep(S,s,l); S.cyl(0,10,22.5,0,1.35,(232,232,230),'metal',18); S.cyl(0,21.6,22.6,0,1.5,(206,208,208),'metal',18); S.seg=None
    rep(S,9058,82); poutre(S,(0,19,0),(-22,16.5,-14),1.3,(226,228,228)); S.seg=None
    cuve(S,9049,49.6,5.2,5.9,(196,186,166),26,'beton'); cuve(S,8998,64.2,3.4,11.9,(178,164,142),24,'beton',3,0); cuve(S,9138,71,4.6,4.2,(200,190,170),22,'beton',2); cuve(S,9145,57,1.9,3.7,(206,206,198),14); cuve(S,9150,58.5,1.9,3.7,(206,206,198),14); cuve(S,9141,55.5,1.9,3.7,(206,206,198),14)
    rouille=(118,78,60); gris=(112,114,110)
    for q in((9152,58,3,3,3,gris),(9172,64,3,4,5,rouille),(9163,84,3,3,4,gris),(9139,84,3,2,3,gris),(9205,66,4,3,2,gris),(9024,62,5,3,2,(150,154,154)),(9040,66,3,3,4,(150,154,154)),(9190,60,2,7,2,(126,110,96))): charpente(S,*q[:5],3.,3.6,c=q[5])
    rack(S,[(9120,84),(9150,78),(9190,90)],8,gris); rack(S,[(9129,64),(9150,78)],6,gris); rack(S,[(9030,30),(9027,62),(9050,72)],6,gris); rack(S,[(9106,88),(9125,96)],7,gris)
    for s,l,r,h,c in((9176,70,1.1,17,(206,206,200)),(9181,66,.9,21,(196,182,150)),(9186,75,1.3,15,(190,190,184)),(9168,78,.8,19,(210,208,200)),(9196,82,2.6,16.9,(206,200,186)),(9157,66,1.2,10,(214,214,208))): cuve(S,s,l,r,h,c,14)
    for i in range(7): rep(S,9191+i*.9,57+i*5.4); [S.cyl(x,8,9.2,0,1.9,(186,188,186),'metal',14) for x in(-2.2,2.2)]; S.box(-4.6,4.6,5.2,8,-2.4,2.4,(150,152,150),'metal'); S.seg=None
    chateau(S)
def showroom(S):
    "pôle automobile à étage : dalle sur poteaux, hall vitré et bandeaux sombres (sans enseignes)"
    noir=(40,42,46); cl=(196,196,190); y0=ysl(10400,45)
    def bloc(s0,s1,l0,l1,H,fac,st):
        o=dict(c=[tuple(Wsl(*p)) for p in((s0,l0),(s1,l0),(s1,l1),(s0,l1))],s=[s0,s1]); return batir(S,o,dict(st,fac=fac),H)
    bloc(10349,10388,41.5,62,13.2,vitrine,dict(mur=noir,bas=(176,176,172),toit='plat',ctoit=(96,98,102),hb=5.0,tt=2.2))
    rep(S,10388,41.5); L=77
    S.box(0,L,4.4,5.1,-40,.3,cl,'beton'); S.poly([(0,5.12,-40),(L,5.12,-40),(L,5.12,.3),(0,5.12,.3)],(0,1,0),(112,112,110),'enduit')
    for x in np.arange(3,L,8.): [S.box(x-.25,x+.25,-1,4.4,d-.25,d+.25,cl,'beton',bas=0,haut=0) for d in(-1.,-12,-24,-36)]
    S.box(0,L,5.1,6.1,-.1,.1,cl,'beton')
    for x in np.arange(6,L,12.): S.box(x-.35,x+.35,5.1,10.2,-1.0,-.3,(206,206,202),'beton')
    for a,b in((4,22),(44,76)): S.box(a,b,8.6,11.2,-1.2,-.2,noir,'metal')
    for a,b in((22,44),): [S.box(a,b,y,y+.18,-.9,-.7,(200,202,202),'metal') for y in(8.8,10.8)]; [poutre(S,(x,8.9,-.8),(x+2,10.8,-.8),.12,(200,202,202)) for x in np.arange(a,b-1,2.)]; [poutre(S,(x+2,8.9,-.8),(x,10.8,-.8),.12,(200,202,202)) for x in np.arange(a,b-1,2.)]
    S.box(26,50,5.1,8.2,-22,-5,(214,214,208),'nervure'); S.seg=None
def voiture_fer(S,s,l,a,L=25.,c=(196,200,202)):
    rep(S,s,l,a); S.box(-L/2,L/2,.95,3.9,-1.42,1.42,c,'metal'); S.box(-L/2,L/2,3.9,4.25,-1.05,1.05,sh(c,.8),'metal'); 
    for e in(-1,1): S.q(-L/2+1.5,L/2-1.5,2.2,3.1,e*1.43,(34,40,46),'verre',.3) if e>0 else S.poly([(-L/2+1.5,2.2,-1.43),(L/2-1.5,2.2,-1.43),(L/2-1.5,3.1,-1.43),(-L/2+1.5,3.1,-1.43)],(0,0,-1),(34,40,46),'verre',.3)
    for x in(-L/2+4,L/2-4): S.box(x-1.6,x+1.6,.25,1.0,-1.1,1.1,(58,54,50),'metal')
    S.seg=None
def citerne(S,s,l,a,c=(214,216,216),tr=(40,86,140),y0=0):
    rep(S,s,l,a); L=11.; r=1.18; y=2.35; n=14; P=[(y+r*np.cos(2*np.pi*i/n),r*np.sin(2*np.pi*i/n)) for i in range(n+1)]
    for (u,v),(p,q) in zip(P[:-1],P[1:]): S.poly([(-L/2,u,v),(L/2,u,v),(L/2,p,q),(-L/2,p,q)],(0,(u+p)/2-y,(v+q)/2),c,'metal'); [S.poly([(e*L/2,u,v),(e*L/2,p,q),(e*(L/2+.3),y,0)],(e,0,0),sh(c,.9),'metal') for e in(-1,1)]
    S.box(-L/2+.5,L/2,.95,1.2,-.5,.5,(48,48,50),'metal'); [S.cyl for _ in ()]
    for x in(-4.2,-2.9,-1.6):
        for e in(-1,1): m=12; [S.poly([(x+.5*np.cos(a_),.5+.5*np.sin(a_),e*1.2),(x+.5*np.cos(b_),.5+.5*np.sin(b_),e*1.2),(x,.5,e*1.2)],(0,0,e),(34,34,35),'sombre') for a_,b_ in [(2*np.pi*i/m,2*np.pi*(i+1)/m) for i in range(m)]]; S.box(x-.5,x+.5,.3,.7,e*.95-.2,e*.95+.2,(34,34,35),'sombre')
    if tr: S.box(L/2+.6,L/2+2.7,.9,3.4,-1.2,1.2,tr,'peint'); S.q(L/2+2.2,L/2+2.65,2.1,2.9,1.21,(30,36,42),'verre',.2); S.box(L/2+2.71,L/2+2.74,2.0,3.0,-1.05,1.05,(30,36,42),'verre'); S.box(L/2+.4,L/2+2.6,.3,.9,-1.15,1.15,(40,40,42),'metal')
    S.seg=None
CP=json.load(open(D+'cotes_ponts.json')) if os.path.exists(D+'cotes_ponts.json') else {}
if __name__=='__main__':
    S=Bati(); M={}; E=[]
    def lot(s0,k0): [M.setdefault(int(np.clip(s0//100,67,107)),[]).append(j) for j in range(k0,len(S.P))]
    for i,st,H in LISTE:
        o=BL[i]; k0=len(S.P); P,g,h=batir(S,o,st,H); E.append((P,g,h)); lot(float(np.mean(o['s'])),k0)
    # façade bleue de l'usine et bâtiment long adossé au mur
    k0=len(S.P)
    for (c,H,f) in(([(9077,34.6),(9092,37.8),(9090,49),(9075,46)],17.2,bleu),([(9072,31),(9109,38.6),(9107.4,44.6),(9070.6,37.2)],7.2,bleu)): 
        o=dict(c=[tuple(Wsl(*p)) for p in c],s=[9070,9106]); batir(S,o,dict(fac=f,mur=(66,150,190),toit='plat',ctoit=(80,150,186)),H)
    lot(9080,k0)
    for a in range(9186,9269,21):
        k0=len(S.P); b=min(9269,a+21); H=3.3; q=[Wsl(a,15.35),Wsl(b,15.35),Wsl(b,23.6),Wsl(a,23.6)]; S.g=ysl((a+b)/2,20); y0=S.g; c=(150,84,68)
        monde(S,[pt3(q[0],y0+H),pt3(q[1],y0+H),pt3(q[2],y0+H+1.3),pt3(q[3],y0+H+1.3)],c,'tuile',(0,1,0)); L_=seg(S,q[2],q[3]); S.g=y0; S.seg=(S.seg[0],S.seg[1],S.seg[2]*(1 if (S.seg[2]@(q[2]-q[1]))>0 else -1)); halle_mur(S,L_,H+1.3,{}) if 0 else S.mur(0,L_,-.5,H+1.3,[],(176,166,150),'enduit'); S.seg=None
        for e,(u,v) in((-1,(q[0],q[3])),(1,(q[1],q[2]))):
            if (e<0 and a==9186) or (e>0 and b==9269): d=(q[1]-q[0])*e; monde(S,[pt3(u,y0-.5),pt3(v,y0-.5),pt3(v,y0+H+1.3),pt3(u,y0+H)],(176,166,150),'enduit',(d[0],0,d[1]))
        lot(a,k0); E.append((np.array(q),y0,5))
    k0=len(S.P); saintfons(S); lot(9100,k0)
    k0=len(S.P); showroom(S); lot(10390,k0)
    # ---- ponts
    T_=T; yS=lambda s:float(T_['hS'][int(s)]); yN=lambda s:float(T_['hN'][int(s)])
    for a,b in((6716,6800),(6800,6900),(6900,6990),(7016,7100),(7100,7180),(7180,7246),(10239,10301),(10479,10548),(10637,10700),(10700,10760)):
        k0=len(S.P); r=range(a,b+1,4); ep=2.0 if a<7300 else 1.5
        tablier(S,PD.a7(T_,a,b,'S'),[yS(s)-.12 for s in r],ep,cor=.05,rail=None,dessus=0); tablier(S,PD.a7(T_,a,b,'N'),[yN(s)-.12 for s in r],ep,cor=.05,rail=None,dessus=0)
        if a<7180:
            for s in([6756,6806,6856,6906,6956,7046,7096,7146]): 
                if a<=s<b: 
                    X,Z,tx,tz=[v[0] for v in frame(G,np.array([float(s)]))]
                    for l in(3,12,-6,-14): p=Wsl(s,l); S.seg=(p,np.array([-tz,tx]),np.array([tx,tz])); S.g=0; S.box(-1.6,1.6,-9,(yS(s) if l>0 else yN(s))-ep,-.7,.7,BET,'beton'); S.seg=None
        lot(a,k0)
        if a==7180: lot(7510,k0)   # vu aussi depuis la bretelle, en dessous
    k0=len(S.P)
    for s in(7502,7514): 
        for d in(-10.2,): p=Wsl(s,d); X,Z,tx,tz=[v[0] for v in frame(G,np.array([float(s)]))]; pile(S,p[0],p[1],(tx,tz),yS(7225)-2.1,(.55,.55),.6)
    for s in(7530,7542): p=Wsl(s,-10.8); X,Z,tx,tz=[v[0] for v in frame(G,np.array([float(s)]))]; pile(S,p[0],p[1],(tx,tz),yN(7215)-2.1,(.55,.55),.6)
    lot(7520,k0)
    routes=[]
    from scipy.spatial import cKDTree
    for f in json.load(open(D+'routes.json')):
        if str(f['properties'].get('position_par_rapport_au_sol') or 0)=='0':
            c=np.array(f['geometry']['coordinates'] if f['geometry']['type']=='LineString' else f['geometry']['coordinates'][0]); x,z=c[:,0]-X0,Y0-c[:,1]
            if x.min()<1900 and x.max()>1700 and z.min()<4760 and z.max()>4540: q=resample(np.c_[x,z],max(2,int(np.hypot(np.diff(x),np.diff(z)).sum()/2))); routes.append(q)
    KR=cKDTree(np.concatenate(routes)); libre=lambda x,z:KR.query([x,z])[0]>4.4 and not(lambda s,l:7560<s<7760 and -1.6<l<10.8)(*[float(v[0]) for v in sl(np.array([x]),np.array([z]))])
    for K_,E_,mil,lg in(('V1',PD.V1,.49,((.045,.2,0),(.25,.12,1),(.45,.2,0),(.53,.2,0),(.75,.12,1),(.955,.2,0))),('V2',PD.V2,0,((.09,.2,0),(.5,.12,1),(.91,.2,0)))):
        k0=len(S.P); n=10; A,B=resample(E_[0],n),resample(E_[1],n); C=(A+B)/2; top=np.interp(np.linspace(0,1,n+1),np.linspace(0,1,25),CP[K_]); print('viaduc',top.round(1)); tablier(S,E_,top,1.35,milieu=mil,lignes=lg)
        for i in range(1,n):
            d=C[min(n,i+1)]-C[i-1]
            for t in((.2,.42,.62,.84) if mil else (.32,.7)):
                p=A[i]*(1-t)+B[i]*t
                if i%2==0 and libre(*p): pile(S,p[0],p[1],(B[i]-A[i]),top[i]-1.3,(.55,.5),1.0)
        for i in(0,n): culee(S,A[i],B[i],top[i]-.5)
        lot(7650,k0)
    # murs de soutènement en retour du viaduc
    k0=len(S.P)
    for L,ytop in(([(1816.6,4689),(1817.6,4703),(1819.6,4720),(1821.2,4736),(1817.6,4747),(1809,4754.4),(1797,4757.4),(1784,4755.6)],[3.95,4.0,4.0,4.1,4.3,4.6,4.9,5.2]),([(1772.3,4682),(1768.6,4692),(1764,4705),(1759.5,4718)],[1.2,.8,.2,-.6])):
        for (a,b),(u,v) in zip(zip(L[:-1],L[1:]),zip(ytop[:-1],ytop[1:])):
            L_=seg(S,np.array(a,float),np.array(b,float)); S.g=0
            for d,n_ in((-.3,-1),(.3,1)): S.poly([(0,-4.5,d),(L_,-4.5,d),(L_,v,d),(0,u,d)],(0,0,n_),sh(BET,.95),'beton')
            S.poly([(0,u,-.3),(L_,v,-.3),(L_,v,.3),(0,u,.3)],(0,1,0),sh(BET,1.08),'beton'); [S.box(x-.05,x+.05,min(u,v)-.1,min(u,v)+.95,-.05,.05,(156,160,160),'metal',bas=0) for x in np.arange(.5,L_,2.5)]; S.poly([(0,u+.6,.06),(L_,v+.6,.06),(L_,v+.9,.06),(0,u+.9,.06)],(0,0,1),(166,170,170),'metal'); S.poly([(0,u+.6,-.06),(L_,v+.6,-.06),(L_,v+.9,-.06),(0,u+.9,-.06)],(0,0,-1),(166,170,170),'metal'); S.seg=None
    lot(7650,k0)
    k0=len(S.P); n=12; E_=PD.V3; A,B=resample(E_[0],n),resample(E_[1],n); top=np.interp(np.linspace(0,1,n+1),np.linspace(0,1,25),CP['V3']); print('9890',top.round(1)); tablier(S,E_,top,1.35,lignes=((.1,.2,0),(.5,.12,1),(.88,.2,0)))
    for l,s0 in((-6.9,9893),(11.6,9893),(-24,9893)):
        for s in(s0-2.4,s0+2.6): p=Wsl(s,l); pile(S,p[0],p[1],(0,1),float(np.interp(p[0],A[:,0],top))-1.3,(.5,.4),.55)
    for i in(0,n): culee(S,A[i],B[i],top[i]-.5)
    lot(9890,k0)
    for nom,E_,s0,Lp,rail in(('8675',PD.v4(),8675.5,(-13.8,-.45,15.6),'garde'),('9572',PD.v5(),9571,(-14.6,-.35,15.2),'garde')):
        k0=len(S.P); n=8; A,B=resample(E_[0],n),resample(E_[1],n); top=np.interp(np.linspace(0,1,n+1),np.linspace(0,1,25),CP['V4' if nom=='8675' else 'V5']); print(nom,top.round(1)); tablier(S,E_,top,1.15,cor=.2,rail=rail,lignes=((.2,.12,0),(.5,.12,1),(.8,.12,0)))
        for l in Lp:
            for ds in(-3.,3.): dd=0 if nom=='8675' else -l*.13; p=Wsl(s0+ds+dd,l); X,Z,tx,tz=[v[0] for v in frame(G,np.array([s0]))]; pile(S,p[0],p[1],(tx,tz),float(np.interp(l,(-34,34),(top[0],top[-1])))-1.1,(.55,.3),.6)
        for i in(0,n): culee(S,A[i],B[i],top[i]-.4)
        lot(s0,k0)
    # ---- voies ferrées sous la D383
    RAILS=[[(10495,-60),(10499,2),(10503,45),(10508,92)],[(10512.6,-60),(10513,5),(10516,50),(10518.6,92)],[(10516.8,-60),(10517.2,5),(10520.2,50),(10522.8,92)],[(10521.4,-60),(10521.8,5),(10524.8,50),(10527.4,92)],[(10526,-60),(10526.2,5),(10529.2,50),(10531.6,92)],[(10641,-56),(10674,6.4),(10692,38),(10710,71.4),(10717,90)],[(10672,-24),(10703,-7),(10719,6.5),(10731,16.3),(10767,46),(10798,72)],[(10700,-40),(10729,-6.7),(10742,7.1),(10750,16.3),(10790,51)]]
    for L in RAILS: k0=len(S.P); voie(S,L); lot(np.mean([p[0] for p in L]),k0)
    k0=len(S.P)
    for i in range(4): l=18+i*26; p,q=Wsl(10500.5+l*.075,l),Wsl(10501+l*.075+.075,l+1); X,Z,tx,tz=[v[0] for v in frame(G,np.array([10502.]))]; d=q-p; voiture_fer(S,10500.7+l*.078,l,float(np.arctan2(d@np.array([-tz,tx]),d@np.array([tx,tz]))))
    for l in(-40,12,60):   # portiques caténaires
        for s in(10509.5,10531.5): rep(S,s+l*.06,l); S.box(-.15,.15,0,8.2,-.15,.15,(120,96,84),'metal'); S.seg=None
        a,b=Wsl(10509.5+l*.06,l),Wsl(10531.5+l*.06,l); S.g=ysl(10520,l); L_=seg(S,a,b); [S.box(0,L_,y,y+.12,-.06,.06,(120,96,84),'metal') for y in(7.4,8.1)]; [poutre(S,(x,7.5,0),(x+1.1,8.1,0),.07,(120,96,84)) for x in np.arange(0,L_-1,1.1)]; S.seg=None
    lot(10510,k0)
    # citernes garées et en stationnement
    for s,l,a,c,t in((8182,23.4,0,(214,216,216),(196,52,46)),(8240,23,3.1416,(222,224,222),(40,86,140)),(8296,23.6,0,(206,210,212),None),(8330,38,0,(214,216,216),(60,110,170)),(8372,42,0,(206,208,206),None),(8318,34.6,0,(222,224,222),(200,60,50))): k0=len(S.P); citerne(S,s,l,a,c,t); lot(s,k0)
    for s,l,a,c in((8386,29,.04,(196,120,44)),(8362,36.4,.05,(140,54,50)),(8497,37.5,.03,(232,234,232))): k0=len(S.P); rep(S,s,l,a); S.box(-6.4,6.4,1.1,3.8,-1.22,1.22,c,'nervure'); S.box(-6.2,6.2,.7,1.1,-1.1,1.1,(60,58,56),'metal'); S.seg=None; lot(s,k0)
    R=random.Random(5)
    for s,l in((8493,44.4),(8493,47.8),(8526,43),(8530,48.6),(8536,51.8),(8450,34)): k0=len(S.P); rep(S,s,l,.08); c=R.choice([(190,96,50),(70,96,140),(150,54,50),(196,120,60)]); [S.box(-5.8,5.8,.95,1.2,z-.1,z+.1,c,'metal') for z in(-.5,.5)]; [S.box(x-.08,x+.08,.95,1.35,-1.1,1.1,c,'metal') for x in np.arange(-5.6,5.7,1.4)]; [S.box(x-.45,x+.45,.05,.95,z-.15,z+.15,(36,36,38),'sombre') for x in(-4.6,-3.4) for z in(-1,1)]; S.seg=None; lot(s,k0)
    PY=[]
    for s,l,h in((7858,19.3,41.2),(8043,-25.7,41.2),(8310,-37,41.2),(8627,-62,47.2),(9003,-42.9,54.2),(9383,-33.9,41.2),(9602,-38.7,41.2),(9776,-22.8,28.8),(9785,-34.8,28.7),(10059,-42.9,43.2),(10129,-36.8,33.2)): k0=len(S.P); PY.append(pylone(S,s,l,h,0,(104,122,116))); lot(s,k0)
    for s,l,h in((10403,-42,46),(10630,44.7,46),(10735,118,45)): k0=len(S.P); PY.append(pylone_tube(S,s,l,h)); lot(s,k0)
    json.dump(PY,open(D+'pyl.json','w')); pickle.dump(E,open(D+'rue.pkl','wb')); tot=0
    import glob; [os.remove(f) for f in glob.glob(OUT+'i[0-9]*.bin')]
    for c,J in sorted(M.items()):
        v=np.concatenate([S.P[j] for j in J]);n=np.concatenate([S.N[j] for j in J]);col=np.concatenate([S.C[j] for j in J]); o=0; I=[]
        for j in J: b0=S.I[j].min(); I.append(S.I[j]-b0+o); o+=len(S.P[j])
        i=np.concatenate(I); lo=v.min(0);ex=(v.max(0)-lo).clip(1e-3);nv=len(v);p=np.zeros((nv,4),np.uint16);p[:,:3]=np.round((v-lo)/ex*65535); n3=n[:,:3]*ex; n3/=np.linalg.norm(n3,axis=1,keepdims=True)+1e-12; nn=np.zeros((nv,4),np.int8);nn[:,:3]=np.round(n3*127);nn[:,3]=np.round(np.clip(n[:,3],0,1)*127)
        open(OUT+f'i{c}.bin','wb').write(np.array([nv,i.size],np.uint32).tobytes()+np.r_[lo,ex].astype('<f4').tobytes()+p.tobytes()+nn.tobytes()+col.astype(np.uint8).tobytes()+i.astype(np.uint16 if nv<65536 else np.uint32).tobytes()); tot+=i.size//3; print(c,nv,i.size//3,end=' | ')
    print('\ntotal',tot)
