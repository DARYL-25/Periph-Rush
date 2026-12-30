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
