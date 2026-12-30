from imm import *
Z=[]   # (s0,s1,fonction)
def bat(s0,s1):
    def deco(f): Z.append((s0,s1,f)); return f
    return deco
BLANC=(236,233,224); GRIS=(150,152,150)
def ancien(S,s0,s1,H,mur,trim,cols,w,rows,opt={},rdc=(),soc=None,hs=4.4,bandes=(),special=None,balc=(),fs='pierre',fm='enduit',murbas=None,d=0):
    "immeuble lyonnais ordinaire : rdc de pierre, étages enduits"
    soc=soc or (166,158,146); T=[]; B=[]
    for i,r in enumerate(rows):
        o=dict(mur=mur,trim=trim,**opt); o.update(r[2] if len(r)>2 else {}); cc=o.pop('cols',cols); ww=o.pop('w',w)
        for c in cc: T.append((c-ww/2,c+ww/2,r[0],r[1])); B.append((c,ww,r[0],r[1],o))
    for a,b,u,v,*_ in rdc: T.append((a,b,u,v))
    lim=murbas[0] if murbas else hs
    S.mur(s0,s1,-.8,H,T,lambda n:soc if n<hs else (murbas[1] if murbas and n<lim else mur),lambda n:fs if n<hs else (murbas[2] if murbas and n<lim else fm),ex=())
    for c,ww,u,v,o in B:
        if murbas and u<lim: o=dict(o,mur=murbas[1],fmur='pierre')
        S.baie(c,ww,u,v,o)
    for a,b,u,v,t,*k in rdc: S.ouv(a,b,u,v,t,soc,**(k[0] if k else {}))
    S.box(s0,s1,hs-.12,hs+.12,0,.16,trim)
    for h in bandes: S.bandeau(s0,s1,h,trim)
    for a,b,h,dd,k in balc: S.balcon(a,b,h,dd,trim,**k)
    # bords des tableaux grille/hauteurs : soubassement
    S.box(s0,s1,-.8,.45,0,.05,sh(soc,.86),'pierre',cot=0)

@bat(342.5,350.4)
def b(S,s0,s1):
    m,t=(218,172,132),(226,190,152); o=dict(ram=.5,vol=(92,96,98),etat='p',lamb=0,enc=.16,deco=1,fronton='plat')
    ancien(S,s0,s1,21.3,m,t,[348.95,346.15,343.45],1.12,[(5.05,7.3,dict(ram=.55)),(8.65,10.8),(12.2,14.15),(15.7,17.5,dict(fronton='arc')),(19.35,20.9,dict(fronton=0,ram=0,etat='o',enc=0))],o,
      [(345.2,350.15,0,3.8,'v',dict(c=(66,72,76))),(342.85,344.4,0,3.1,'p',dict(c=(110,114,112)))],hs=4.3,soc=(150,138,126),bandes=(8.42,11.9,15.4),balc=[(344.6,347.75,4.95,.85,{})],murbas=(8.3,(212,166,124),'appareil')); S.egout(s0-.1,s1+.1,21.2,21.5,1.15)
@bat(350.4,359.1)
def b(S,s0,s1):
    m,g=(222,162,98),(158,146,136); o=dict(ram=.42,enc=.15,lamb=.24)
    ancien(S,s0,s1,19.4,m,g,[357.4,354.55,351.8],1.2,[(5.35,7.65,dict(trim=(228,178,112),etat='f')),(9.6,11.55),(13.3,15.2),(16.8,18.55)],o,
      [(357.5,358.7,0,3.5,'p',dict(c=(86,92,82))),(353.45,355.75,.15,3.5,'v',dict(c=(120,112,94))),(350.75,352.95,.15,3.5,'v',dict(c=(120,112,94)))],hs=4.3,soc=(220,166,104),fs='enduit',bandes=(8.55,),murbas=(8.5,g,'appareil')); S.egout(s0,s1,19.25,19.5,.95); S.descente(s1-.05,0,19.2)
@bat(359.1,376)
def b(S,s0,s1):
    m,t=(222,196,176),(232,214,196); C=[375.5,373.5,370.85,368.2,365.65,363.05,360.5]
    ancien(S,s0,s1,20.2,m,t,C,1.32,[(4.95,7.6,dict(ram=.6)),(9.05,11.4,dict(ram=.55,deco=1)),(13.1,15.05),(16.4,18.35)],dict(enc=.13),
      [(372.5,374.45,0,3.5,'v'),(369.9,371.85,0,3.5,'v'),(367.5,368.85,.1,3.4,'v'),(364.7,366.6,0,3.6,'v'),(362.1,364.05,0,3.6,'m',dict(c=(118,116,114))),(359.6,361.5,0,3.6,'v')],hs=4.15,soc=(158,148,138),bandes=(8.82,12.95,16.2),balc=[(364,372.6,4.6,.9,{})])
    S.egout(s0,s1,20.05,20.5,1.0); S.descente(369.5,0,20)
    for x in(371.2,365.6,360.6):   # lucarnes
        S.box(x-.75,x+.75,20.8,22.2,-2,-.3,(150,140,128),'enduit'); S.q(x-.5,x+.5,21,22,-.28,(40,44,48),'verre',.3)
        for g in(-1,1): S.poly([(x+g*1.05,22.1,-.1),(x,22.9,-.1),(x,22.9,-2.4),(x+g*1.05,22.1,-2.4)],(g*.6,1,0),(158,100,74),'tuile')
        S.poly([(x-.95,22.15,-.2),(x+.95,22.15,-.2),(x,22.85,-.2)],(0,0,1),(120,112,100),'peint')

def verre(S,s0,s1,H,etages,trous,pas,gr,flancs=()):
    for se,sg,pr in flancs:
        S.cote=(se,float(latp(np.array([se-sg*.05]))[0]),sg); verre(S,0,pr,H,etages,[(2.2,3.5,1.5,5.65),(6.4,7.7,1.5,5.65)],pas,gr); S.cote=None
    st=(196,152,116); cl=(204,190,166); R=S.R
    S.mur(s0,s1,-.8,6.0,[t[:4] for t in trous],lambda n:cl if n<1.4 or n>5.85 else st,lambda n:'pierre' if n<1.4 or n>5.85 else 'moellon')
    S.box(s0,s1,-.8,1.4,0,.04,cl,'pierre',cot=0); S.box(s0-.05,s1+.05,5.88,6.12,-.6,.12,(214,202,180),'pierre')
    for a,b,u,v,*k in trous:
        S.tableau(a,b,u,v,.55,(78,84,88),'peint'); [S.box(x0,x1,y0,y1,0,.05,(84,90,94),'peint') for x0,x1,y0,y1 in((a-.1,a,u-.1,v+.1),(b,b+.1,u-.1,v+.1),(a,b,v,v+.1),(a,b,u-.1,u))]
        S.vitre(a,b,u,v,-.55); m=u+(v-u)*.43; S.box(a,b,m-.05,m+.05,-.55,-.49,(70,76,80),'peint'); 
        if b-a>1.6: S.box((a+b)/2-.04,(a+b)/2+.04,u,v,-.55,-.49,(70,76,80),'peint')
    # chaînes de pierre
    x=s0+2.4
    while x<s1-1:
        if not any(a-.6<x<b+.6 for a,b,*_ in trous):
            for i in range(9): w=.52 if i%2 else .3; S.box(x-w,x+w,1.42+i*.49,1.42+i*.49+.45,0,.035,(212,200,178),'pierre')
        x+=4.3
    S.q(s0,s1,5.9,6.8,-1.0,(18,19,21),'sombre'); S.poly([(s0,6.7,-1),(s1,6.7,-1),(s1,6.7,.2),(s0,6.7,.2)],(0,-1,0),(40,42,44),'peint')
    n=round((s1-s0)/pas); w=(s1-s0)/n; pr=None
    for j,(u,v) in enumerate(zip(etages[:-1],etages[1:])):
        for i in range(n):
            a,b=s0+i*w,s0+(i+1)*w; r=R.random(); fen=r<gr; top=j==len(etages)-2; hh=v+(R.uniform(-.25,.25) if top else 0); jn=.02; cad=(50,55,60)
            if fen:   # châssis vitré en retrait, bandeau plein en tête
                S.vitre(a,b,u+.12,hh-.72,.02,'verre',(58,70,80)); S.q(a,b,hh-.72,hh,.05,(116,126,134),'serigraphie',R.random()); S.box(a,b,hh-.76,hh-.68,.02,.1,cad,'peint',cot=0); S.box(a,b,u,u+.12,0,.12,cad,'peint',cot=0)
                for x in(a,b): S.box(x-.035,x+.035,u,hh,0,.13,cad,'peint',haut=top)
                S.croix(a,b,u,hh,.03,R,.5)
            else:   # panneau sérigraphié basculé : un angle décollé de la façade
                e=[.06,.06,.06,.06]; g=R.choice([0,1]); am=R.uniform(.22,.5); e[g]=am; e[3-g if g==0 else 2]=am*R.uniform(.2,.6); q=[(a+jn,u+.02,e[0]),(b-jn,u+.02,e[1]),(b-jn,hh-.02,e[2]),(a+jn,hh-.02,e[3])]
                c=sh((128,138,146),R.uniform(.82,1.12)); S.poly(q,(0,0,1),c,'serigraphie',R.random())
                S.poly([(a+jn,u+.02,0),(b-jn,u+.02,0),q[1],q[0]],(0,-1,0),(24,26,28),'sombre'); S.poly([(a+jn,hh-.02,0),(b-jn,hh-.02,0),q[2],q[3]],(0,1,0),(70,76,80),'metal')
                S.poly([(a+jn,u,0),q[0],q[3],(a+jn,hh,0)],(-1,0,0),(66,72,76),'metal'); S.poly([(b-jn,u,0),q[1],q[2],(b-jn,hh,0)],(1,0,0),(66,72,76),'metal')
                S.croix(a+jn,b-jn,u,hh,lambda x,y:((1-x)*((1-y)*e[0]+y*e[3])+x*((1-y)*e[1]+y*e[2]))+.012,R,1)
    S.q(s0,s1,6.7,H,-.02,(34,38,42),'peint'); S.toit(s0,s1,H-.1,12)
def _croix(S,a,b,u,v,d,R,p):
    "filets blancs croisés, courbes, de la sérigraphie"
    df=d if callable(d) else (lambda x,y:d); w=b-a;h=v-u
    for _ in range(2 if R.random()<p else 1):
        x0,x1=R.choice([(0.05,.8),(.95,.25),(.3,1.),(.7,.0)]); cb=R.uniform(-.28,.28); n=5; P=[(x0+(x1-x0)*i/n+cb*np.sin(np.pi*i/n),i/n) for i in range(n+1)]; P=[(min(.985,max(.015,x)),y) for x,y in P]
        for (x,y),(X,Y) in zip(P[:-1],P[1:]): e=.018; S.poly([(a+x*w-e,u+y*h,df(x,y)),(a+x*w+e,u+y*h,df(x,y)),(a+X*w+e,u+Y*h,df(X,Y)),(a+X*w-e,u+Y*h,df(X,Y))],(0,0,1),(198,208,212),'peint')
Bati.croix=_croix
@bat(391,426.5)
def b(S,s0,s1): verre(S,s0,s1,31.8,[6.75,10.55,13.85,17.1,20.5,23.95,27.3,31.8],[(420.9,421.9,1.5,5.75),(417.1,418.45,1.5,5.75),(408.35,410.7,0,5.75),(403.4,404.75,1.5,5.75),(400.95,402.25,1.5,5.75),(396.75,398,1.5,5.75),(392.7,394,1.5,5.75)],1.36,.42,[(391,-1,12),(426.5,1,12)])
@bat(476.6,511.8)
def b(S,s0,s1): verre(S,s0,s1,22,[6.75,10.6,13.95,17.4,22.1],[(509.3,510.65,1.5,5.65),(505.3,506.6,1.5,5.65),(501.1,502.4,1.5,5.65),(498.65,499.9,1.5,5.65),(492.7,495.1,0,5.65),(484.5,485.9,1.5,5.65),(482.1,482.95,1.5,5.65),(477.85,478.65,1.5,5.65)],1.39,.46,[(476.6,-1,12),(511.8,1,12)])

@bat(221.7,240.4)
def b(S,s0,s1):   # cours de Verdun / quai Perrache : immeuble aux balcons en saillie
    m,t=(222,208,184),(230,219,199); C=[238.6,235.6,232.6,229.4,226.3,223.4]
    ancien(S,s0,s1,22.6,m,t,C,1.3,[(5.0,7.4,dict(ram=.5)),(8.6,11.1,dict(ram=.5)),(12.2,14.6,dict(ram=.5)),(15.8,18.1,dict(ram=.5)),(19.3,21.4,dict(ram=.45))],dict(enc=.14,deco=1),
      [(236.2,239.6,0,3.9,'v',dict(c=(60,66,68))),(231.4,234.6,0,3.9,'v',dict(c=(60,66,68))),(229.2,230.6,0,3.6,'p'),(225.4,228.4,0,3.9,'v'),(222.4,224.6,0,3.9,'r')],hs=4.4,soc=(190,178,158),bandes=(8.2,),
      balc=[(230.9,237.4,8.45,.85,{}),(230.9,237.4,12.05,.85,{}),(230.9,237.4,15.65,.85,{}),(s0+.2,s1-.2,19.15,.8,{})])
    S.corniche(s0,s1,22.3,23.2,.6,t,dent=1); S.box(239.2,240.3,22.8,26.2,-3.5,-1.2,(178,96,66),'moellon'); S.descente(s1,0,22)
@bat(240.4,257.2)
def b(S,s0,s1):   # immeuble d'angle : comble mansardé, lucarnes cintrées derrière un balcon filant
    m,t=(228,218,198),(234,226,210); C=[255.6,253.0,250.3,247.4,244.7,242.0]; w=1.22; rows=[(5.1,7.35),(8.7,10.95),(12.3,14.5),(15.75,17.9)]; o=dict(enc=.13,ram=.5,deco=1,vol=(120,118,112),clamb=(214,212,204))
    def rdc(so): return [(254.3,256.4,0,3.7,'v',dict(c=(70,92,130))),(251.6,253.6,0,3.7,'v'),(248.6,250.6,0,3.6,'p',dict(c=(96,60,40))),(246.4,247.9,0,3.6,'p',dict(c=(110,74,56))),(243.7,245.7,0,3.7,'v'),(241.1,243.0,0,3.7,'v')]
    ancien(S,s0,s1,19.2,m,t,C,w,rows,o,rdc(0),hs=4.4,soc=(206,198,182),bandes=(8.25,),balc=[(251.7,254.3,8.55,.8,{}),(243.4,246,8.55,.8,{}),(251.7,254.3,15.6,.8,{}),(243.4,246,15.6,.8,{})])
    def comble(a,b_,cs):
        S.balcon(a+.05,b_-.02,19.35,.85,t,cons=0,rh=.95); S.corniche(a,b_,18.6,19.2,.5,t)
        S.mur(a,b_,19.2,22.3,[(c-.6,c+.6,19.5,21.75) for c in cs],m,'enduit',d=-.55)
        for c in cs: S.box(c-.85,c-.6,19.4,21.8,-.55,-.35,t,bas=0); S.box(c+.6,c+.85,19.4,21.8,-.55,-.35,t,bas=0); S.q(c-.6,c+.6,19.5,21.75,-.8,(40,46,50),'verre',.2); S.croisee(c-.6,c+.6,19.5,21.75,-.72); n=6; P=[(c+.95*np.cos(np.pi*i/n),21.8+.5*np.sin(np.pi*i/n)) for i in range(n+1)]; S.poly([(x,y,-.33) for x,y in P],(0,0,1),t,'pierre'); [S.poly([(p[0],p[1],-.33),(q[0],q[1],-.33),(q[0],q[1],-1.4),(p[0],p[1],-1.4)],(0,1,0),(112,116,120),'metal') for p,q in zip(P[:-1],P[1:])]
        S.poly([(a,22.2,-.5),(b_,22.2,-.5),(b_,24.4,-2.0),(a,24.4,-2.0)],(0,.7,1),(78,80,86),'tuile')
    comble(s0,s1,C)
    for x in(241.2,248.8): S.box(x-.5,x+.5,22.8,26.4,-3.4,-1.4,(186,98,64),'moellon'); [S.cyl(x+g,26.4,26.9,-2.4,.13,(170,84,54),'pierre',6) for g in(-.25,.25)]
    # retour sur la rue latérale, visible depuis le pont
    S.cote=(s1-.0,31.15,1); D=[1.6,4.4,7.2,10.0,12.8,15.6]; T=[(c-.55,c+.55,u,v) for c in D for u,v in rows]; R=[(c-.85,c+.85,.2,3.6) for c in D]
    S.mur(0,17.2,-.8,19.2,T+R,lambda n:(206,198,182) if n<4.4 else m,lambda n:'pierre' if n<4.4 else 'enduit')
    for c in D:
        for u,v in rows: S.baie(c,1.1,u,v,dict(o,mur=m,trim=t))
        S.ouv(c-.85,c+.85,.2,3.6,'v',(206,198,182))
    S.box(0,17.2,4.28,4.5,0,.14,t); S.bandeau(0,17.2,8.25,t); comble(0,17.2,D); S.box(16.6,17.6,21,26,-2,0,(186,98,64),'moellon'); S.cote=None
    S.toit(s0,s1,24.4,17)
@bat(266.6,294)
def b(S,s0,s1):   # arcades de la gare de Perrache, pavillon à fronton
    S.g=1.45; pi,ap,br=(196,184,160),(222,212,190),(188,112,76); bl=(120,136,152); H=8.3
    A=[(272.1,2.2,3.9),(278.2,1.85,4.1),(283.5,1.85,4.1),(288.7,1.7,4.1)]; T=[(c-r,c+r,-.1,y+r+.02) for c,r,y in A]
    S.mur(s0,s1,-.8,H,T,pi,'moellon')
    for c,r,y in A:
        a,b_=c-r,c+r; h=y+r+.02; S.tableau(a,b_,-.1,h,.7,pi,'pierre'); S.arche(c,r,y,h,pi,br,e=.7); S.q(a,b_,-.1,h,-.7,bl,'nervure'); S.box(a,b_,2.95,3.1,-.7,-.55,(84,92,100),'peint')
        S.vitre(a+.35,b_-.35,3.2,y+r*.72,-.66); [S.box(x-.03,x+.03,3.2,y+r*.72,-.66,-.6,(66,72,78),'peint') for x in np.linspace(a+.35,b_-.35,6)]; [S.box(a+.35,b_-.35,q-.03,q+.03,-.66,-.6,(66,72,78),'peint') for q in(3.8,4.5)]
        S.vitre(a+.5,c+r*.3,1.2,2.6,-.66); S.box(a+.45,c+r*.3+.05,1.1,1.2,-.7,-.6,(84,92,100),'peint')
    for x in(267.2,275.3,280.9,286.1,290.9,293.6): 
        for i in range(17): k=.5 if i%2 else .38; S.box(max(s0,x-k),min(s1,x+k),i*.46-.1,i*.46+.32,0,.08,ap,'pierre')
    S.box(s0-.1,s1,7.75,8.0,0,.16,ap); S.box(s0-.15,s1,8.0,8.35,-.6,.3,ap); S.toit(s0,s1,8.3,20); S.rampe(278,s1,8.35,9.4,.1,(92,98,100),pas=.2)
    def pav(a,b_,cs,fr):
        cr=(232,218,186); W=[(c-.55,c+.55,9.6,11.4) for c in cs]; S.mur(a,b_,8.3,12.6,W,cr,'enduit')
        for c in cs: S.tableau(c-.55,c+.55,9.6,11.4,.25,br); S.arche(c,.55,10.85,11.4,cr,br,'enduit',e=.25,b=.26,n=6); S.vitre(c-.55,c+.55,9.6,11.4,-.24); [S.box(x0,x1,y0,y1,0,.05,br,'pierre') for x0,x1,y0,y1 in((c-.8,c-.55,9.5,10.85),(c+.55,c+.8,9.5,10.85),(c-.8,c+.8,9.35,9.6))]; S.box(c-.03,c+.03,9.6,11.38,-.24,-.18,(90,70,52),'peint')
        S.box(a-.25,b_+.25,12.45,12.65,0,.35,ap)
        if fr:
            m=(a+b_)/2; S.poly([(a-.2,12.6,0),(b_+.2,12.6,0),(m,14.35,0)],(0,0,1),cr,'enduit')
            for g,x in((-1,a-.35),(1,b_+.35)): S.poly([(x,12.6,.35),(m,14.65,.35),(m,14.35,.35),(x+g*-.5,12.6,.35)],(0,0,1),ap,'pierre'); S.poly([(x,12.65,.4),(m,14.7,.4),(m,14.7,-19),(x,12.65,-19)],(g*.4,1,0),(178,116,88),'tuile'); S.poly([(x,12.6,.35),(m,14.62,.35),(m,14.62,0),(x,12.6,0)],(-g*.4,-1,0),sh(ap,.7),'pierre')
    L0=S.lat; S.lat=lambda s:L0(s)+1.5; pav(268.7,277.6,[270.4,273.15,275.9],1); S.lat=L0
    # retour côté rue : trois grandes arcades enduites, puis le long pan du pavillon
    S.cote=(s0,30.4,-1); B=[(3.4,2.0,3.7),(8.7,2.0,3.7),(14.0,2.0,3.7)]; S.mur(0,20,-.8,H,[(c-r,c+r,-.1,y+r+.02) for c,r,y in B],pi,'moellon')
    for c,r,y in B: S.tableau(c-r,c+r,-.1,y+r+.02,.5,pi,'pierre'); S.arche(c,r,y,y+r+.02,pi,br); S.q(c-r,c+r,-.1,y+r+.02,-.5,(226,212,184),'enduit'); S.q(c-.5,c+.5,-.1,2.2,-.47,(96,104,110),'peint')
    for x in(.5,6.05,11.35,16.7): [S.box(max(0,x-(.5 if i%2 else .38)),x+(.5 if i%2 else .38),i*.46-.1,i*.46+.32,0,.08,ap,'pierre') for i in range(17)]
    S.box(0,20,7.75,8.0,0,.16,ap); S.box(0,20,8.0,8.35,-.6,.3,ap); S.cote=(268.7,31.9,-1); pav(0,19,[1.9,5.0,8.1,11.2,14.3,17.2],0); S.cote=None
@bat(330.6,342.5)
def b(S,s0,s1):   # parking de pierre et sa rampe ronde
    st=(182,172,156); cd=(202,194,178); H=12.2; B=[(1.7,2.7),(5.1,6.1),(8.9,9.9)]
    S.mur(335.0,s1,-.8,H,[(336.0,341.7,u,v) for u,v in B],st,'moellon')
    for u,v in B: S.tableau(336.0,341.7,u,v,.55,st,'moellon'); S.q(336.0,341.7,u,v,-.55,(34,33,31),'sombre'); S.box(335.9,341.8,u-.14,u,0,.1,cd,'beton'); [S.box(x-.13,x+.13,u,v,-.3,-.05,cd,'beton') for x in(337.4,338.85,340.3)]; S.q(336,341.7,u,u+.3,-.3,(150,144,132),'beton')
    S.box(335.0,s1,H-.05,H+.28,-.4,.18,cd,'beton'); S.toit(330.6,s1,H+.1,14); S.descente(341.9,0,12)
    c,d,r=333.1,-.75,2.3
    for u,v in zip([-.8]+[b for _,b in B],[a for a,_ in B]+[12.7]): S.cyl(c,u,v,d,r,st,'moellon',22)
    for u,v in B: S.cyl(c,u,v,d,r-.45,(34,33,31),'sombre',18); S.cyl(c,u-.14,u,d,r+.1,cd,'beton',22); S.cyl(c,v,v+.12,d,r+.1,cd,'beton',22); [S.cyl(c+(r-.2)*np.cos(t),u,v,d+(r-.2)*np.sin(t),.11,cd,'beton',6) for t in np.linspace(.2,2.94,6)]
    S.cyl(c,12.7,13.0,d,r+.16,cd,'beton',22); n=22; S.poly([(c+(r+.16)*np.cos(2*np.pi*i/n),13.0,d+(r+.16)*np.sin(2*np.pi*i/n)) for i in range(n)],(0,1,0),cd,'beton')
    S.poly([(330.6,-.8,-1),(330.6,-.8,-14),(330.6,H,-14),(330.6,H,-1)],(-1,0,0),st,'moellon')
@bat(426.5,476.6)
def b(S,s0,s1):   # ancien bâtiment des douanes, entre les deux immeubles de verre
    mo=(196,152,116); m,t=(232,206,164),(222,212,190); C=[466.6,461.35,456.3,451.2,446.3,441.1,436.1]
    for a,b_ in((426.5,430.05),(470.95,476.6)): S.mur(a,b_,-.8,5.9,[],mo,'moellon'); S.box(a,b_,5.85,6.1,-.7,.1,t)
    a0,b0=430,471; T=[(c-.5,c+.5,6.55,8.75) for c in C]; R=[(c-.72,c+.72,.85,2.55) for c in C if c!=451.2]; A=[(c-.95,c+.95,2.95,4.0) for c in C if c!=451.2]; D=(450.0,452.4,0,4.75)
    S.mur(a0,b0,-.8,11.3,T+R+A+[D],lambda n:t if n<2.95 else m,lambda n:'appareil' if n<2.95 else 'enduit')
    for c in C: S.baie(c,1.0,6.55,8.75,dict(mur=m,trim=t,enc=.24,etat='o',lamb=0,men=(150,146,136)))
    for q in R: S.tableau(*q,.3,t,'pierre'); S.croisee(*q,-.28,(120,116,108)); S.rampe(q[0],q[1],q[2],q[3],-.06,(52,52,50),pas=.15)
    def arc(c,y,r,haut,k=1.34,n=9):
        for g in(-1,1):
            P=[(c+g*r*np.cos(np.pi/2*i/n),y+r*np.sin(np.pi/2*i/n)) for i in range(n+1)]
            for (a,u),(b_,v) in zip(P[:-1],P[1:]):
                S.poly([(a,u,0),(b_,v,0),(b_,haut,0),(a,haut,0)],(0,0,1),t,'pierre'); q=lambda x,yy:(c+(x-c)*k,y+(yy-y)*k,.05); S.poly([(a,u,.05),(b_,v,.05),q(b_,v),q(a,u)],(0,0,1),t,'pierre'); S.poly([(a,u,.05),(b_,v,.05),(b_,v,-.3),(a,u,-.3)],(-g,-1,0),sh(t,.7),'pierre')
    for c in C:
        if c==451.2: continue
        S.vitre(c-.95,c+.95,2.95,4.0,-.3); arc(c,2.98,.95,4.0,1.5); [S.poly([(c,2.95,-.2),(c+.95*np.cos(a)-.02,2.95+.95*np.sin(a),-.2),(c+.95*np.cos(a)+.02,2.95+.95*np.sin(a),-.2)],(0,0,1),(52,52,50),'metal') for a in np.linspace(.2,2.94,9)]
    S.tableau(*D,.7,t,'pierre'); S.vitre(D[0],D[1],0,4.75,-.72); S.rampe(D[0],D[1],0,4.7,-.45,(40,40,40),pas=.13); arc(451.2,3.55,1.2,4.75,1.42)
    S.bandeau(a0,b0,2.95,t,.22,.12); S.bandeau(a0,b0,5.35,t,.2,.12); S.bandeau(a0,b0,6.2,t,.3,.1)
    for x0,x1 in((a0,434.0),(468.6,b0)):   # pavillons d'angle en pierre, meurtrières, lanterne
        S.box(x0,x1,-.8,10.4,0,.09,t,'appareil'); [S.q(x-.06,x+.06,u,v,.095,(30,30,30),'sombre') for x in((x0+x1)/2-.5,(x0+x1)/2+.5) for u,v in((.9,2.4),(3.6,4.9),(6.8,8.6))]
        S.mur(x0+.1,x1-.1,11.4,14.2,[(x0+.9,x1-.9,12.4,13.8)],m,'enduit',d=-.5); S.q(x0+.9,x1-.9,12.4,13.8,-.62,(96,90,80),'persienne'); S.egout(x0-.2,x1+.2,14.1,14.3,.35)
        for x,g in((x0+.1,-1),(x1-.1,1)): S.poly([(x,11.4,-.5),(x,11.4,-4.5),(x,14.2,-4.5),(x,14.2,-.5)],(g,0,0),m,'enduit')
    S.corniche(a0-.1,b0+.1,10.4,11.5,.75,t,dent=1); S.poly([(a0,11.5,.7),(b0,11.5,.7),(b0,13.2,-6),(a0,13.2,-6)],(0,1,.3),(170,112,84),'tuile')
@bat(538,559.9)
def b(S,s0,s1):
    m,t=(228,180,134),(186,136,100); C=[557.9,555.1,552.35,549.1,545.85,543.05,540.2]
    ancien(S,s0,s1,17.3,m,t,C,1.32,[(5.15,7.5,dict(ram=.45)),(9.3,11.55,dict(ram=.45)),(13.3,15.4,dict(ram=.42))],dict(enc=.1,vol=(206,202,192),clamb=(226,224,216)),
      [(556.7,558.8,0,3.9,'r',dict(c=(184,184,178))),(553.75,555.9,0,3.9,'v'),(551.1,553.05,0,3.9,'v'),(547.95,550.35,0,4.05,'g',dict(arc=1.1)),(544.75,546.9,0,3.9,'v',dict(c=(214,212,204))),(541.2,543.6,0,3.9,'v',dict(c=(150,60,72))),(538.55,540.6,0,3.9,'v',dict(c=(110,54,66)))],hs=4.75,soc=(178,164,144),bandes=(9.05,13.05),balc=[(553.6,557,9.2,.85,{}),(541.8,544.5,9.3,.75,{})])
    S.egout(s0-.2,s1,17.05,17.4,.85); S.descente(547.6,0,17); [S.box(x-.28,x+.28,0,4.4,0,.12,(188,174,152)) for x in(538.25,544.15,547.4,550.85,553.4,556.3,559.35)]
@bat(559.9,575.4)
def b(S,s0,s1):
    m,t=(238,212,164),(236,218,182); C=[573.3,570.4,567.35,564.5,561.6]; w=1.16
    ancien(S,s0,s1,19.6,m,t,C,w,[(5.0,7.45,dict(fronton='plat')),(8.75,11.1,dict(fronton='plat')),(12.75,15.0,dict(ram=.5)),(16.4,18.35)],dict(enc=.17,men=(206,206,200),lamb=.2,deco=1),
      [(572.7,573.95,1.35,3.5,'g'),(569.8,571.05,1.35,3.5,'g'),(566.25,568.4,0,3.5,'p',dict(c=(146,92,48))),(563.85,565.1,1.35,3.5,'g'),(561,562.25,1.35,3.5,'g')],hs=4.3,soc=(226,202,158),fs='enduit',bandes=(8.25,12.05),
      balc=[(s0+.1,s1-.1,16.3,1.0,{}),(569.1,575.2,8.55,.85,{}),(560.1,565.8,8.55,.85,{}),(565.7,569.3,12.6,.85,{}),(569.1,575.2,4.75,.85,{}),(560.1,565.8,4.75,.85,{})])
    for a,b_ in((s0,1),(s1,-1)):   # chaînes d'angle
        for i in range(33): k=.62 if i%2 else .42; h=4.4+i*.45; S.box(min(a,a+b_*k),max(a,a+b_*k),h,h+.4,0,.06,t,'pierre')
    S.corniche(s0-.1,s1+.05,19.25,20,.62,t,dent=1); S.box(s0,s1,-.8,.8,0,.08,(206,184,146))
@bat(575.4,591.3)
def b(S,s0,s1):
    m,t=(226,208,182),(234,222,202); C=[589.2,586.8,584.4,582.2,579.8,577.35]
    ancien(S,s0,s1,19.4,m,t,C,1.12,[(5.35,7.6,dict(ram=.4)),(9.25,11.35,dict(ram=.35)),(13.2,15.2,dict(ram=.4)),(16.85,18.65,dict(ram=.4))],dict(enc=.15,deco=1),
      [(588.4,590.1,.9,3.5,'r',dict(c=(190,188,178))),(585.85,587.4,.9,3.5,'g'),(582,584.4,0,3.9,'p',dict(arc=.55,c=(152,156,146))),(578.5,580.55,0,3.5,'v',dict(c=(224,222,214))),(575.75,578.05,.5,3.5,'v',dict(c=(120,126,124)))],hs=4.6,soc=(206,192,170),bandes=(9.0,12.8,16.55),
      balc=[(585.2,588.35,9.05,.8,{}),(577.9,581,9.05,.8,{}),(585.2,588.35,5.15,.8,{}),(577.9,581,5.15,.8,{})])
    S.corniche(s0,s1,19.15,20.35,.5,t); [S.box(x,x+.75,20.2,22.0,-1.4,-.5,(196,120,86),'moellon') for x in(582.2,584.0)]
@bat(591.3,605.9)
def b(S,s0,s1):
    m,t=(236,166,118),(238,226,208); C=[603.7,600.9,597.8,594.5,592.05]
    ancien(S,s0,s1,18.2,m,t,C,1.2,[(5.75,7.75),(9.9,11.85),(13.3,15.25),(16.55,17.5,dict(w=.95,ram=.5,etat='o',lamb=0))],dict(enc=.15,vol=(214,210,202),lamb=0),
      [(602.7,604.7,0,3.9,'v'),(599.6,601.75,0,3.9,'v'),(596.2,598.85,0,4.05,'v',dict(arc=1.2,c=(222,220,212))),(593.65,595.65,0,3.9,'v'),(591.7,592.75,0,3.9,'m')],hs=4.75,soc=(216,192,160),bandes=(9.4,13.05)); S.egout(s0,s1,18.05,18.4,.6)

@bat(605.9,648.6)
def b(S,s0,s1):
    br,bl=(142,96,78),(226,224,216); n=[6.6,10.0,13.45,16.95,20.55]; C=[607.0+2.752*i for i in range(16)]; C[-1]=min(C[-1],s1-.75); cad=(58,60,62)
    for j,(u,v) in enumerate(zip(n[:-1],n[1:])):
        T=[(c-.62,c+.62,u+.1,v-.1) for c in C]; S.mur(s0,s1,u,v,T,br,'nervure' if 0 else 'moellon' if 0 else 'beton',d=0)
        for c in C:
            a,b=c-.62,c+.62; S.tableau(a,b,u+.1,v-.1,.38,(170,96,62),'beton'); S.vitre(a,b,u+.1,v-.1,-.38); S.box(a,a+.36,u+.1,v-.1,-.38,-.3,(66,56,50),'peint'); S.box(b-.05,b,u+.1,v-.1,-.38,-.3,cad,'peint'); S.box(a,b,u+1.0,u+1.05,-.38,-.31,cad,'peint',cot=0)
            r=S.R.random()
            if r<.5: S.q(a+.36,b-.05,v-.1-(v-u-.2)*S.R.uniform(.4,1),v-.1,-.3,(120,112,102),'persienne')
    for u in n: S.box(s0-.15,s1+.15,u-.2,u+.12,-.4,.2,bl,'beton')
    S.rampe(s0,s1,20.7,21.7,.05,(120,124,126),pas=.9); S.q(s0+8,s1,20.6,23.6,-3.2,(120,118,114),'nervure'); S.toit(s0,s1,20.66,14); S.box(s0+8,s1,23.6,23.8,-9,-2.4,(150,150,146),'beton')
    # rez-de-chaussée en retrait, poteaux ronds
    S.poly([(s0,6.4,0),(s1,6.4,0),(s1,6.4,-1.3),(s0,6.4,-1.3)],(0,-1,0),(150,148,142),'beton'); S.box(s0,637.2,5.7,6.4,-1.3,0,(96,98,98),'nervure')
    S.ouv(s0,637.2,-.1,5.7,'v',(110,110,108),e=1.25,c=(70,74,76)); [S.cyl(x,-.2,5.8,-.35,.2,(232,230,222)) for x in(608.3,613.8,619.55,624.9,630.2,635.6)]
    O=[(645.2,647.4,0,4.5),(642.3,644.4,0,4.5),(638.9,641.6,0,4.5)]; so=(196,184,166); S.mur(637.2,s1,-.8,6.4,O,so,'appareil'); [S.ouv(*o,'v',so) for o in O]

@bat(662.6,682.8)
def b(S,s0,s1):
    m,t=(230,208,184),(236,220,200); C=[681.85,679.15,676.05,673.35,670.15,667.8,665.45,663.35]
    ancien(S,s0,s1,15.7,m,t,C,1.12,[(5.0,7.1),(8.55,10.75),(12.2,14.5)],dict(enc=.13,ram=.35),
      [(680,682.2,.6,3.4,'r'),(677.2,679.4,1.2,2.6,'v'),(672.2,674.2,0,3.5,'v'),(669.6,671,0,3.5,'p'),(665.8,668.6,0,3.4,'v',dict(c=(150,30,34))),(663,664.5,.8,3.5,'g')],hs=4.45,soc=(214,200,180),fs='enduit',bandes=(),
      balc=[(675,680.8,11.95,.85,dict(deco=0)),(675,680.8,8.25,.85,dict(deco=0)),(675,680.8,4.75,.85,dict(deco=0)),(664.1,669,11.95,.85,dict(deco=0)),(664.1,669,8.25,.85,dict(deco=0)),(664.1,669,4.75,.85,dict(deco=0))]); S.corniche(s0,s1,15.45,16.15,.5,(196,186,170))
@bat(682.8,691.1)
def b(S,s0,s1):
    ancien(S,s0,s1,17.9,(232,202,178),(236,216,198),[689.75,686.95,684.3],1.15,[(4.95,6.95),(8.2,10.25),(11.95,13.8),(15.25,17.05)],dict(enc=.12,ram=.4),[(683.2,690.75,0,3.6,'v',dict(c=(150,34,36)))],hs=4.2,soc=(152,38,40),fs='peint',bandes=(15.05,)); S.egout(s0,s1,17.7,18,.8)
@bat(691.1,700.4)
def b(S,s0,s1):
    ancien(S,s0,s1,15.3,(224,164,136),(230,192,170),[698.95,695.95,692.9],1.1,[(5.0,6.95),(8.35,10.85,dict(ram=.5,deco=1)),(12.75,14.55)],dict(enc=.15),[(694.3,700,0,3.6,'v',dict(c=(150,34,38))),(691.7,693.8,0,3.6,'r')],hs=4.4,soc=(196,176,158),bandes=(7.75,)); S.corniche(s0,s1,15.2,15.75,.5,(206,192,178)); S.descente(s1,0,15)
@bat(700.4,715.6)
def b(S,s0,s1):
    ancien(S,s0,s1,15.5,(216,152,126),(226,184,162),[713.75,710.95,707.9,704.6,701.85],1.12,[(5.0,6.95),(8.35,10.85,dict(ram=.5,deco=1)),(12.75,14.6)],dict(enc=.15),[(710.2,715.3,0,3.6,'v',dict(c=(44,78,56))),(706.7,709.4,0,3.9,'n'),(703.2,705.7,0,3.5,'r',dict(c=(206,206,200))),(700.9,702.95,0,3.6,'v')],hs=4.4,soc=(172,154,138),bandes=(7.75,)); S.corniche(s0,s1,15.3,16.0,.55,(214,204,190))
@bat(715.6,735.7)
def b(S,s0,s1):
    m=(228,182,150); L=[(730.75,735.1,13.0,15.1),(715.95,720.4,13.0,15.1)]
    S0=S.mur
    def mur(a,b,u,v,T,c,f,d=0,ex=()): S0(a,b,u,v,T+L,c,f,d,ex)
    S.mur=mur
    ancien(S,s0,s1,15.5,m,(234,200,172),[733.65,730.75,728.25,725.4,722.6,719.75,717.05],1.16,[(5.1,7.75,dict(ram=.4)),(9.2,11.7,dict(ram=.45,deco=1)),(13.0,15.1,dict(cols=[728.25,725.4,722.6],ram=.7,deco=1))],dict(enc=.1),
      [(732.45,734.75,0,3.5,'p',dict(arc=.5,c=(96,66,44))),(730,731.6,.8,3.5,'g',dict(arc=.3)),(727.45,729,0,3.8,'p',dict(arc=.3)),(724.6,726.1,.8,3.8,'g',dict(arc=.3)),(721.75,723.3,.8,3.8,'g',dict(arc=.3)),(716.2,720.3,0,4.2,'p',dict(arc=.6,c=(74,54,42)))],hs=4.6,soc=(226,214,190),fs='enduit',bandes=(),balc=[(720.9,729.6,4.85,.8,dict(deco=0))]); del S.mur
    for a,b_,u,v in L: S.tableau(a,b_,u,v,1.6,m); S.q(a,b_,u,v,-1.6,sh(m,.55),'enduit'); S.rampe(a,b_,u,u+.75,-.05)
    S.egout(s0,s1,15.25,15.6,.7)

GH=(206,198,188); LV=(128,122,112)
def lam(S,a,b,u,v,d=.03):   # brise-soleil à lames horizontales
    n=max(1,int((v-u)/.24)); S.q(a,b,u,v,d-.12,(70,66,60),'sombre')
    for i in range(n): y=u+(v-u)*i/n; S.poly([(a,y+.02,d+.05),(b,y+.02,d+.05),(b,y+.17,d-.05),(a,y+.17,d-.05)],(0,.5,1),LV,'peint')
def petites(S,L,c=(224,222,214)):
    for a,b,u,v in L: S.tableau(a,b,u,v,.22,c,'peint'); S.croisee(a,b,u,v,-.2,(210,210,204),bat=1,trav=())
@bat(735.7,746)
def b(S,s0,s1):
    et=[5.1,8.4,11.2,14.0,16.75,19.5,21.7]; W=[(739.55,740.25,u+.75,u+2.0) for u in et[1:-1]]+[(736.85,737.6,u+.75,u+2.0) for u in et[1:-1]]; O=[(736.2,740.6,0,2.1),(740.8,742.2,0,2.0)]
    S.mur(s0,s1,-.8,22.8,W+O,GH,'beton'); petites(S,W); S.ouv(*O[0],'n',GH); S.ouv(*O[1],'m',GH)
    for u,v in zip(et[:-1],et[1:]): lam(S,740.35,742.1,u+.08,v-.08); lam(S,737.75,739.3,u+.08,v-.08); S.box(s0+.6,743.4,v-.05,v+.07,0,.09,(84,84,82),'peint')
    lam(S,743.35,744.05,2.8,20.2); lam(S,736.3,738.1,3.3,5.0); lam(S,739.0,740.7,3.3,5.0); S.toit(s0,s1,22.7,14)
@bat(746,754.6)
def b(S,s0,s1):
    O=[(747.6,750.1,0,2.5)]; S.mur(s0,s1,-.8,22.6,O,GH,'beton'); S.ouv(*O[0],'v',GH); S.box(747,750.6,2.55,2.9,0,1.2,(150,146,140),'metal')
    for a,b_,u in((747.65,749.3,3.1),(750.35,752.05,6.6),(753.1,754.55,6.6)):
        lam(S,a,b_,u,21.4); S.box((a+b_)/2-.45,(a+b_)/2+.45,21.4,22.0,0,.45,GH,'beton')
        for y in(7.0,9.6,12.4,15.1,17.8,20.5): S.box((a+b_)/2-.36,(a+b_)/2+.36,y-.05,y+1.0,0,.1,(210,208,200),'peint'); S.vitre((a+b_)/2-.3,(a+b_)/2+.3,y,y+.95,.105)
    S.toit(s0,s1,22.5,14)
@bat(754.6,777.4)
def b(S,s0,s1):
    et=[5.1,8.25,11.05,13.9,16.7,19.5,21.9]; O=[(774.6,776.9,.3,1.65),(771.7,774.2,.3,1.75),(768.2,770.2,.3,1.75),(765.5,767.7,.3,1.75),(762.9,764.4,.3,2),(758.6,761,.3,2),(755.4,758.4,.3,2)]; D=(761.25,762.7,0,2.2)
    S.mur(s0,s1,-.8,22.5,O+[D],lambda n:sh(GH,.93) if n<5 else GH,'beton'); [S.ouv(*o,'v',GH,e=.2) for o in O]; S.ouv(*D,'v',GH)
    for v in et[1:-1]: S.box(s0,s1,v-.05,v+.07,0,.09,(84,84,82),'peint')
    S.box(s0,s1,4.85,5.08,0,.14,(96,96,94),'peint'); S.box(s0-.05,s1+.05,22.3,22.55,-.5,.12,sh(GH,.85),'beton')
    for u,v in zip(et[:-1],et[1:]):
        for c in(771.45,765.1,758.7):
            lam(S,c-1.0,c+1.0,u+.1,v-.1)
            for g in(-.45,.45): S.box(c+g-.3,c+g+.3,u+.7,u+2.0,0,.12,(214,212,204),'peint'); S.vitre(c+g-.24,c+g+.24,u+.76,u+1.94,.125)
    for a,b_ in((772.1,773.4),(769.1,769.95),(766,767),(762.1,763),(760.1,761.6),(756.4,757.3)): lam(S,a,b_,2.95,4.7)
    S.toit(s0,s1,22.4,14)
@bat(777.4,782)
def b(S,s0,s1):
    S.mur(s0,s1,-.8,23.4,[],GH,'beton'); lam(S,778.95,781.4,2.6,23.2)
    for y in(7.2,9.7,12.6,15.4,18.0,20.8): 
        for c in(779.6,780.8): S.box(c-.32,c+.32,y,y+1.05,0,.12,(214,212,204),'peint'); S.vitre(c-.26,c+.26,y+.06,y+.99,.125)
    S.toit(s0,s1,23.3,14)

@bat(794,805.3)
def b(S,s0,s1):
    m,t=(232,184,140),(228,212,186); T=[]; C=[803.4,801.05,798.85,796.75]
    ancien(S,s0,s1,9.3,m,t,C,1.12,[(5.1,7.4,dict(etat='p',vol=(226,224,214),lamb=0,ram=.5)),(1.25,3.75,dict(etat='f',vol=(222,220,210),lamb=0))],dict(enc=.16),[],hs=.6,soc=(182,166,146),bandes=(4.4,)); S.egout(s0-.3,s1+.3,9.05,9.4,.7)
    for a,b_ in((s0,1),(s1,-1)):
        for i in range(19): k=.6 if i%2 else .4; S.box(min(a,a+b_*k),max(a,a+b_*k),.6+i*.45,1.0+i*.45,0,.05,t,'pierre')
def bureaux(S,s0,s1,et,baies,hb,hr):
    an=(78,82,84); R=S.R; H=et[-1]
    S.q(s0,s1,hb,H,-.25,(46,50,54),'peint')
    for u,v in zip(et[:-1],et[1:]):
        S.box(s0,s1,v-.32,v,-.25,.14,an,'peint'); x=s0
        while x<s1-.2:
            if any(a<=x+.3<b and u>=h0-.2 and v<=h1+.4 for a,b,h0,h1 in baies): x=next(b for a,b,h0,h1 in baies if a<=x+.3<b); continue
            fin=min([s1]+[a for a,b,h0,h1 in baies if a>x and u>=h0-.2 and v<=h1+.4]); w=min(fin-x,R.choice([.35,.35,.7,1.15,1.5])); S.box(x,x+w,u,v-.32,-.1,.2,(224,220,210),'nervure'); x+=w; g=min(fin-x,R.choice([.75,1.0,1.4,1.9]))
            if g>.15: S.vitre(x,x+g,u,v-.32,-.18); m=u+(v-u)*.3; S.box(x,x+g,m,m+.05,-.18,-.1,an,'peint',cot=0); [S.box(y-.03,y+.03,u,v-.32,-.18,-.08,an,'peint',bas=0,haut=0) for y in((x+.03,x+g-.03) if g<1.3 else (x+.03,x+g/2,x+g-.03))]
            x+=max(g,.05)
    for a,b,h0,h1 in baies:
        S.box(a,b,h0,h1,-.2,.62,(60,68,74),'verre'); n=max(2,round((b-a)/1.15)); [S.box(a+(b-a)*i/n-.03,a+(b-a)*i/n+.03,h0,h1,.62,.68,an,'peint') for i in range(n+1)]
        for u in et: 
            if h0-.1<=u<=h1+.1: S.box(a,b,u-.14,u+.05,.62,.69,an,'peint')
        S.box(a-.05,b+.05,h0-.25,h0,-.2,.72,an,'peint')
    S.box(s0,s1,-.8,.12,-.6,0,(110,110,106),'beton'); S.ouv(s0,s1,.1,hb-.45,'v',an,e=.5,c=(66,70,72)); S.box(s0,s1,hb-.45,hb,-.5,.16,an,'peint'); S.box(s0,s1,H,H+.35,-.6,.2,an,'peint'); S.toit(s0,s1,H+.2,14)
@bat(806.8,824.8)
def b(S,s0,s1): bureaux(S,s0,s1,[4.75,8.05,11.35,14.65],[(816.0,820.6,4.8,11.35)],4.75,0); S.q(806.9,813.5,0,4.3,-.3,(84,88,88),'persienne')
@bat(824.8,865.2)
def b(S,s0,s1): bureaux(S,s0,s1,[5.5,8.8,12.1,15.45,18.8,22.0],[(847.4,852.6,8.8,18.8),(826.0,831.2,12.1,22.0)],5.5,0); S.q(856.7,863.1,0,5,-.3,(84,88,88),'persienne')
@bat(866,875)
def b(S,s0,s1):
    c=(214,204,190); S.q(s0,s1,0,20.5,-.5,(60,66,70),'peint'); S.vitre(s0,s1,1.6,4.6,-.4,'vitrine'); S.mur(s0,s1,-.8,1.6,[],c,'pierre')
    for u in(5.0,7.9,10.9,13.9,16.9):
        S.vitre(s0,s1-1.6,u,u+2.6,-.45); [S.box(x-.03,x+.03,u,u+2.6,-.45,-.38,(70,74,76),'peint') for x in np.arange(s0+.05,s1-1.6,1.15)]; S.box(s0,s1-1.4,u-.3,u,-.45,.55,(100,102,102),'peint'); S.rampe(s0,s1-1.4,u,u+1.0,.5,(150,154,156),pas=.9); [S.box(s0,s1-1.4,u+y,u+y+.03,.48,.51,(150,154,156),'metal') for y in(.3,.55,.78)]
    S.box(s1-1.5,s1,0,20.5,-.4,0,c,'appareil'); S.box(s0,s1,19.6,20.7,-.6,.1,c,'beton'); S.toit(s0,s1,20.6,14)
@bat(875,904)
def b(S,s0,s1):
    c=(224,214,202); an=(66,70,72); T=[]; C=[895.4,892.8,890.2,887.6,885.0]
    for x in C: T+=[(x-.53,x+.53,.2,5.0),(x-.53,x+.53,5.95,8.2),(x-.53,x+.53,9.1,21.0)]
    F_=(898.05,899.45,0,18.7); Y=(879.9,883.0,0,16.5); S.mur(s0,s1,-.8,22.4,T+[F_,Y],c,'appareil')
    for a,b_,u,v in T:
        S.tableau(a,b_,u,v,.35,c,'pierre'); S.vitre(a,b_,u,v,-.35)
        for y in np.arange(u+1.0,v,1.12): S.box(a,b_,y-.03,y+.03,-.35,-.29,an,'peint',cot=0)
        for x in(a,b_-.05): S.box(x,x+.05,u,v,-.35,-.29,an,'peint',bas=0,haut=0)
        for y in([2.9] if u<1 else [7.5] if u<7 else [10.95,14.1,17.35]): S.q(a,b_,y,y+(2.1 if u<1 else .6),-.28,(96,92,88),'persienne')
    a,b_,u,v=F_; S.tableau(*F_,1.4,c,'pierre'); S.q(a,b_,u,v,-1.4,sh(c,.6),'beton')
    for h in(2.9,5.6,8.4,11.2,14.0,15.7): S.box(a,b_,h-.12,h,-1.4,.55,(120,122,120),'beton'); S.rampe(a-.6 if h>13.9 else a,b_,h,h+1.0,.5,(140,144,146),pas=.7,cot=1)
    a,b_,u,v=Y; S.tableau(*Y,1.5,c,'pierre'); S.vitre(a,b_,u,v,-1.5)
    for h in(3.1,5.4,8.4,10.9,13.5): S.box(a,b_,h-.35,h+.35,-1.5,-1.4,an,'peint',cot=0)
    for x in np.arange(a,b_+.1,.78): S.box(x-.03,x+.03,u,v,-1.5,-1.42,an,'peint',bas=0,haut=0)
    S.box(s0,s1,22.2,22.5,-.6,.08,(180,176,168),'beton'); S.toit(s0,s1,22.3,14)

def tour(a,b,tg,td):
    "immeubles blancs de la cité : angles arrondis, loggias aux balcons courbes"
    @bat(a,b)
    def f(S,s0,s1):
        c,g=(234,229,219),(196,190,180); et=[5.05,8.4,11.8,15.2,18.7]; H=22.2; r=2.4
        for u0,u1,ce in((a,a+tg,[a+.95,a+tg-1.35]),(b-td,b,[b-.95,b-td+1.35])):
            T=[(x-.55,x+.55,u,u+1.95) for x in ce for u in et]+[(ce[1]-.6,ce[1]+.6,.7,2.75)]; S.mur(u0,u1,-.8,H,T,c,'enduit',ex=[u0+r*k/5 for k in range(6)]+[u1-r*k/5 for k in range(6)])
            for x0,x1,u,v in T:
                S.tableau(x0,x1,u,v,.2,c)
                if u<1: S.q(x0,x1,u,v,-.15,(150,152,148),'rideau')
                elif S.R.random()<.6: S.q(x0,x1,u,v,-.12,(128,122,114),'rideau')
                else: S.croisee(x0,x1,u,v,-.18); S.q(x0,x1,v-.7*S.R.random()-.2,v,-.1,(128,122,114),'rideau')
                S.box(x0-.12,x1+.12,u-.12,u,0,.1,c,'pierre')
            S.box(u0,u1,H-.15,H+.12,-.5,.1,c,'beton'); S.toit(u0,u1,H,12)
        L0=S.lat; e0,e1=a+tg,b-td; S.lat=lambda s:np.full(np.shape(np.atleast_1d(s)),35.9); m=(e0+e1)/2; T=[]
        for x in(e0,e1):   # joues de la loggia
            S.poly([(x,-.8,0),(x,-.8,1.05),(x,H,1.05),(x,H,0)],(1 if x==e0 else -1,0,0),c,'enduit')
        for u in et:
            for g_ in(-1,1): T+=[tuple(sorted((m+g_*.75,m+g_*1.35)))+(u+.2,u+1.6),tuple(sorted((m+g_*1.7,m+g_*2.3)))+(u+.2,u+1.6),tuple(sorted((m+g_*2.9,m+g_*4.6)))+(u-.25,u+1.9)]
        T=[t for t in T if t[0]>e0+.1 and t[1]<e1-.1]; R0=[(m+g_*1.6-.35,m+g_*1.6+.35,1.5,2.9) for g_ in(-1,1)]+[(m+g_*3.6-.7,m+g_*3.6+.7,0,3.0) for g_ in(-1,1)]; R0=[t for t in R0 if t[0]>e0 and t[1]<e1]
        S.mur(e0,e1,-.8,20.9,T+R0,g,'enduit')
        for t in T: S.tableau(*t,.18,g); S.croisee(*t,-.16,bat=2 if t[1]-t[0]>1 else 1,trav=())
        for t in R0: S.ouv(*t,'r' if t[2]<1 else 'g',g,e=.2)
        [S.descente(m+x,0,20.6,(206,204,198)) for x in(-.14,.14)]; S.box(e0,e1,20.75,21.0,-.5,.25,g,'beton'); S.toit(e0,e1,20.9,12)
        for u in et:   # balcons à nez arrondi
            h=u-.55
            for g_,x0 in((1,e0),(-1,e1)):
                L=(e1-e0)/2-1.1; P=[(x0,1.95)]+[(x0+g_*(L-1.5+1.5*np.sin(t)),.25+1.7*np.cos(t)) for t in np.linspace(0,np.pi/2,7)]+[(x0+g_*L,0)]
                for (p,d0),(q,d1) in zip(P[:-1],P[1:]):
                    n=(-(d1-d0)*np.sign(q-p+1e-9) if abs(q-p)>1e-6 else g_,0,abs(q-p)); n=(g_*abs(d1-d0),0,abs(q-p)); S.poly([(p,h-.15,d0),(q,h-.15,d1),(q,h+.62,d1),(p,h+.62,d0)],n,c,'enduit')
                    for y in(.78,.95): S.poly([(p,h+y,d0),(q,h+y,d1),(q,h+y+.035,d1),(p,h+y+.035,d0)],n,(90,92,94),'metal')
                S.poly([(x0,h-.15,0)]+[(p,h-.15,d) for p,d in P],(0,-1,0),(150,146,138),'beton'); S.poly([(x0,h+.0,0)]+[(p,h+.0,d) for p,d in P],(0,1,0),(150,146,138),'beton')
        S.lat=L0
for t in((929.1,946.8,4.2,3.5),(962.7,985.2,4.6,5.2),(998.5,1017.2,3.9,4.5),(1027.7,1051.0,5.1,7.0)): tour(*t)

def plateaux(S,s0,s1,niv,ep,rec,pot,rp,cf,cd,H,lib,vit,ram=1):
    "structure béton filante, façade en retrait"
    S.q(s0,s1,-.8,H,-rec,cf,'peint'); S.poly([(s0,-.5,-rec),(s0,-.5,0),(s0,-.49,0),(s0,-.49,-rec)],(-1,0,0),cd,'beton')
    for i,u in enumerate(niv):
        S.box(s0,s1,u,u+ep[i],-rec,0,cd,'beton')
        if i<len(niv)-1:
            a,b=u+ep[i],niv[i+1]; vit(S,s0,s1,a,b,-rec+.02)
            if ram: S.rampe(s0,s1,a,a+.98,-.1,(70,72,70),pas=.13)
    for x in pot: rp(S,x)
@bat(1073,1112.6)
def b(S,s0,s1):
    niv=[4.7,8.4,12.0,15.6,19.2,22.8,27.3]; cd=(176,168,156)
    def vit(S,a,b,u,v,d):
        n=round((b-a-1)/1.32)
        for i in range(n): x=a+.5+(b-a-1)*i/n; S.vitre(x,x+(b-a-1)/n,u+.25,u+1.95,d+.03); S.box(x-.06,x+.06,u+.2,u+2.0,d,d+.12,(72,64,58),'peint',bas=0,haut=0)
        S.box(a,b,u+1.95,u+2.1,d,d+.14,(60,56,52),'peint')
    plateaux(S,s0,s1,niv,[.28]*6+[.35],1.6,[1075.7,1082.6,1089.3,1095.8,1102.6,1109.5],lambda S,x:S.box(x-.13,x+.13,-.6,27.3,-.2,.02,(188,180,168),'beton'),(94,84,76),cd,27.3,0,vit)
    S.vitre(s0+1,s1-1,.2,3.2,-1.55,'vitrine'); [S.box(x-.05,x+.05,.2,3.2,-1.55,-1.45,(70,72,72),'peint') for x in np.arange(s0+1,s1-1,2.2)]; S.toit(s0,s1,27.64,15)
@bat(1121,1169.6)
def b(S,s0,s1):
    niv=[3.75,7.2,10.8,14.35,17.9,21.4,24.95,28.45]; cd=(196,188,174); P=[1124.9,1130.1,1135.2,1140.35,1147.4,1152.85,1158.2,1163.55]
    def vit(S,a,b,u,v,d):
        X=[a+.3]+P+[b-.3]
        for x0,x1 in zip(X[:-1],X[1:]):
            m=(x0+x1)/2; w=min(1.7,(x1-x0)/2-.45); n=3; q=S.R.randrange(2)
            S.box(m-w-.08,m+w+.08,u,v-.25,d,d+.06,(120,104,86),'bois')
            for i in range(n): S.vitre(m-w+2*w*i/n+.05,m-w+2*w*(i+1)/n-.05,u+.1,v-.45,d+.07); 
            if S.R.random()<.35: S.q(m-w,m-w+2*w/n,u+.1,v-.45,d+.09,(214,208,196),'rideau')
    plateaux(S,s0,s1,niv,[.8]*7+[1.7],1.55,P,lambda S,x:S.cyl(x,-.6,28.5,-.55,.27,(204,196,182)),(150,138,122),cd,30.1,0,vit)
    for x0,x1 in zip([s0+.4]+P,P+[s1-.4]):
        if 1135<x0<1140.4 or 1152<x0<1158: S.box(x0+.4,x1-.4,0,3.7,-1.5,-1.3,cd,'nervure'); continue
        S.vitre(x0+.4,x1-.4,.2,3.6,-1.45,'vitrine'); [S.box(x-.04,x+.04,.2,3.6,-1.45,-1.36,(62,64,64),'peint') for x in np.linspace(x0+.44,x1-.44,4)]
    S.toit(s0,s1,30.1,16)
def grille(S,s0,s1,mir):
    cd=(226,221,208); bo=(176,102,58); f=(lambda x:x) if not mir else (lambda x:s0+s1-x-(0))
    X=[1277.6,1283.75,1290.85,1298.0,1305.0,1311.9,1317.2]; X=[s0+(x-1277.6)*(s1-s0)/39.6 for x in X]; X=sorted(s0+s1-x for x in X) if mir else X
    Y=[(0,3.55),(4.15,6.4),(7.45,10.3),(11.2,14.0),(14.95,17.75),(18.7,21.5),(22.45,25.2),(26.2,29.0)]; T=[(a+.3,b-.3,u,v) for a,b in zip(X[:-1],X[1:]) for u,v in Y]
    S.mur(s0,s1,-.8,30.5,T,cd,'beton')
    for i,(a,b,u,v) in enumerate(T):
        j=i%8; S.tableau(a,b,u,v,.62,cd,'beton')
        if j==7: S.q(a,b,u,u+.75,-.5,bo,'bois'); S.tableau(a,b,u,v,3.4,sh(cd,.8),'beton'); continue
        if j==0: S.vitre(a,b,u,v,-.62,'vitrine'); [S.box(x-.035,x+.035,u,v,-.62,-.52,(58,62,62),'peint') for x in np.linspace(a,b,5)]; S.q(a,b,.95,1.35,-.6,(196,204,200),'serigraphie'); continue
        h=.75 if j==1 else 1.05; S.box(a,b,u,u+h,-.62,-.42,bo,'bois',cot=0); S.vitre(a,b,u+h,v,-.6); n=round((b-a)/1.3)
        for x in np.linspace(a+.05,b-.05,n+1): S.box(x-.055,x+.055,u+h,v,-.6,-.46,sh(bo,.82),'peint',bas=0,haut=0)
    for y in(3.85,7.1,10.75,14.5,18.25,22,25.75): S.box(s0,s1,y-.025,y+.025,0,.004,(120,116,108),'sombre',cot=0)
    for x in X[1:-1]: S.q(x-.018,x+.018,0,30.5,.005,(120,116,108),'sombre')
    S.box(s0,s1,30.45,30.6,-.5,.05,(110,112,110),'metal')
@bat(1277.6,1317.2)
def b(S,s0,s1): grille(S,s0,s1,0)
@bat(1324.2,1363.7)
def b(S,s0,s1): grille(S,s0,s1,1)
@bat(1374.2,1424.6)
def b(S,s0,s1):
    bl=(234,224,214); an=(66,70,74); B=[(7.55,9.45),(11.0,12.3),(14.2,15.85),(17.45,18.8),(20.55,21.95),(23.75,25.2),(27.0,28.75)]
    S.q(s0,s1,-.8,28.6,-.75,(40,44,48),'peint')
    for u,v in B:   # allèges blanches bombées
        n=6; P=[(u+(v-u)*i/n,.34*np.sin(np.pi*(i+.6)/(n+1.2))-.1) for i in range(n+1)]
        for (y,d),(Y,D_) in zip(P[:-1],P[1:]): S.poly([(s0,y,d),(s1,y,d),(s1,Y,D_),(s0,Y,D_)],(0,-(D_-d),Y-y),bl,'beton')
        for y,g in((P[0],-1),(P[-1],1)): S.poly([(s0,y[0],-.75),(s1,y[0],-.75),(s1,y[0],y[1]),(s0,y[0],y[1])],(0,g,0),sh(bl,.8),'beton')
        for s,g in((s0,-1),(s1,1)): S.poly([(s,u,-.75)]+[(s,y,d) for y,d in P]+[(s,v,-.75)],(g,0,0),bl,'beton')
        for x in(1382.0,1390.0,1396.6,1403.2,1409.9,1416.8): S.q(x-.012,x+.012,u,v,.26,(120,112,106),'sombre')
    for (a,u),(v,b_) in zip(B[:-1],B[1:]):
        S.vitre(s0,s1,u,v,-.7); [S.box(x-.05,x+.05,u,v,-.7,-.6,an,'peint',bas=0,haut=0) for x in np.arange(s0+.6,s1,1.33)]
        x=s0+.6+1.33*S.R.randrange(30); S.q(x,x+4,v-.4,v,-.58,(110,110,108),'persienne'); S.q(1381.9,1388.5,u,v,-.62,(46,34,30),'sombre')
    S.ouv(s0,s1,.1,7.5,'v',an,e=.6,c=(150,154,152)); S.box(s0,s1,4.0,4.35,-.6,-.42,(150,154,152),'peint'); S.q(1374.6,1396,.1,3.95,-.5,(196,190,180),'nervure'); S.toit(s0,s1,28.7,14); S.box(1378,1420,28.7,31.6,-9,-3,(190,190,186),'nervure')
@bat(1584,1640.7)
def b(S,s0,s1):
    c,t=(218,211,198),(226,220,208); fe=(56,60,60); an=dict(mur=c,trim=t,enc=.12,ram=.35,fmur='pierre',deco=1,men=(120,122,118),lamb=0,etat='o')
    B=[(1591,1.2,4.75,6.75),(1587.4,1.2,4.75,6.75)]
    def cote(a,b,H,T,h=None): S.mur(a,b,-.8,H,T,c,'pierre')
    # ailes basses
    G1=[(1586.6,1589.2,1.4,3.4),(1589.8,1592.4,1.4,3.4)]; cote(1584,1592.6,9.0,G1); [S.ouv(*g,'g',c) for g in G1]; [S.box(x-.65,x+.65,4.6,7.2,0,.06,t,'pierre') for x in(1587.6,1591.0)]; S.corniche(1584,1592.6,8.1,8.9,.5,t); S.bandeau(1584,1592.6,4.1,t)
    # pylônes et grande arche
    G2=[(1593.4,1596,1.4,3.4)]; cote(1592.6,1596.5,12.9,G2); S.ouv(*G2[0],'g',c); S.corniche(1592.4,1597.6,11.2,12.6,.8,t,dent=1); S.box(1592.7,1597,12.6,13.5,-.8,.1,t)
    G4=[(1611,1613.7,1.4,3.4)]; cote(1610,1614.3,12.9,G4); S.ouv(*G4[0],'g',c); S.corniche(1609.2,1614.6,11.2,12.6,.8,t,dent=1); S.box(1609.8,1614.2,12.6,13.5,-.8,.1,t)
    m=1603.35; W=2.95; D=(m-W,m+W,0,10.0); G3=[(1597.6,1599.4,1.4,3.4),(1607.4,1609.4,1.4,3.4)]
    cote(1596.5,1610,11.6,[D]+G3); [S.ouv(*g,'g',c) for g in G3]; S.tableau(*D,.9,c,'pierre')
    n=10; 
    for g in(-1,1):
        P=[(m+g*W*np.cos(np.pi/2*i/n),7.05+W*np.sin(np.pi/2*i/n)) for i in range(n+1)]
        for (a,u),(b_,v) in zip(P[:-1],P[1:]): S.poly([(a,u,0),(b_,v,0),(b_,10.0,0),(a,10.0,0)],(0,0,1),c,'pierre'); S.poly([(a,u,0),(b_,v,0),(b_,v,-.9),(a,u,-.9)],(-g,-1,0),sh(c,.7),'pierre'); k=1.14; S.poly([(a,u,.12),(b_,v,.12),(m+(b_-m)*k,7.05+(v-7.05)*k,.12),(m+(a-m)*k,7.05+(u-7.05)*k,.12)],(0,0,1),t,'pierre'); S.poly([(m+(b_-m)*k,7.05+(v-7.05)*k,0),(m+(a-m)*k,7.05+(u-7.05)*k,0),(m+(a-m)*k,7.05+(u-7.05)*k,.12),(m+(b_-m)*k,7.05+(v-7.05)*k,.12)],(g,1,0),t,'pierre')
        # fronton cintré
        R=6.85; Q=[(m+g*R*np.cos(np.pi/2*i/n),11.6+4.7*np.sin(np.pi/2*i/n)) for i in range(n+1)]
        for (a,u),(b_,v) in zip(Q[:-1],Q[1:]):
            S.poly([(a,11.6,0),(b_,11.6,0),(b_,v,0),(a,u,0)],(0,0,1),c,'pierre'); S.poly([(a,u,.6),(b_,v,.6),(b_,v,-1),(a,u,-1)],(g*.6,1,0),t,'pierre'); f=.92; q=lambda x,y,d:(m+(x-m)*f,11.6+(y-11.6)*f-.1,d); S.poly([(a,u,.6),(b_,v,.6),q(b_,v,.5),q(a,u,.5)],(0,0,1),t,'pierre'); S.poly([q(a,u,.5),q(b_,v,.5),q(b_,v,0),q(a,u,0)],(-g*.6,-1,0),sh(t,.75),'pierre')
        for i in range(1): x=m+g*5.1; S.box(x-1.5,x+1.5,6.5,6.75,0,.3,t); S.box(x-.75,x+.75,4.6,6.5,0,.05,t)
    S.box(m-.45,m+.45,15.7,16.7,-.3,.75,t); S.q(m-W,m+W,0,6.7,-.9,(66,62,60),'peint'); [S.box(m+x-.03,m+x+.03,0,6.7,-.9,-.85,(50,48,46),'peint') for x in(-1.95,-1,0,1,1.95)]; S.box(m-W,m+W,6.6,6.95,-.9,-.7,fe,'metal'); S.vitre(m-W,m+W,6.95,10,-.88); [S.box(m+x-.05,m+x+.05,6.95,10,-.88,-.78,fe,'metal') for x in(-2.2,-1.5,-.75,0,.75,1.5,2.2)]
    # suite nord : aile, petit immeuble, grand immeuble
    G5=[(1618.1,1619.9,0,2.95),(1614.7,1617.3,1.4,3.4)]; V=[(1618.65,1.25,4.8,6.7),(1615.3,1.25,4.8,6.7)]; cote(1614.3,1620.7,9.0,G5+[(x-w/2,x+w/2,u,v) for x,w,u,v in V]); S.ouv(*G5[0],'m',c); S.ouv(*G5[1],'g',c); [S.baie(*q,dict(an,ram=0)) for q in V]; S.corniche(1614.3,1620.9,7.9,8.7,.5,t); S.bandeau(1614.3,1620.7,4.1,t)
    G6=[(1621.5,1624.1,1.4,3.4),(1624.8,1627.35-.2,1.4,3.4)]; V=[(1625.6,1.3,4.95,7.4),(1622.2,1.3,4.95,7.4),(1625.6,.6,8.75,11.1),(1622.35,.6,8.75,11.1),(1623.95,2.2,8.75,11.1)]; cote(1620.7,1627.2,12.4,G6+[(x-w/2,x+w/2,u,v) for x,w,u,v in V]); [S.ouv(*g,'g',c) for g in G6]; [S.baie(*q,dict(an,ram=.35 if q[1]>1.2 and q[1]<2 else 0)) for q in V]; S.corniche(1620.5,1627.2,11.5,12.2,.7,t,dent=1); S.bandeau(1620.7,1627.2,4.1,t)
    G7=[(1636.4,1639.5,0,2.9),(1633,1634.3,0,2.4),(1628.1,1631.1,1.4,3.4)]; C=[1638.3,1633.95,1629.65]; V=[(x,1.35,4.85,7.35) for x in(1638.3,1629.65)]+[(x,1.2,5.4,7.3) for x in(1635.2,1632.75)]+[(x,1.35,8.7,11.0) for x in C]+[(x,1.05,12.4,14.05) for x in C]+[(x,1.05,16.3,17.65) for x in C]
    cote(1627.2,1640.7,18.0,G7+[(x-w/2,x+w/2,u,v) for x,w,u,v in V]); S.ouv(*G7[0],'n',c); S.ouv(*G7[1],'p',c); S.ouv(*G7[2],'g',c); [S.baie(*q,dict(an,ram=.35 if 8<q[2]<15 else 0)) for q in V]; S.bandeau(1627.2,1640.7,4.1,t); S.corniche(1627,1640.8,17.7,18.4,.6,(130,132,130)); S.corniche(1627.1,1640.8,14.9,15.4,.5,t,arr=0)
    for x in(1638.3,1629.65): S.box(x-2.3,x+2.3,15.35,15.5,0,.5,t); [S.poly([(x+g*2.3,15.5,.5),(x,16.75,.5),(x,16.5,.5),(x+g*1.8,15.5,.5)],(0,0,1),t,'pierre') or S.poly([(x+g*2.3,15.5,0),(x+g*2.3,15.5,.5),(x,16.75,.5),(x,16.75,0)],(g*.5,1,0),t,'pierre') for g in(-1,1)]; S.poly([(x-1.9,15.5,.08),(x+1.9,15.5,.08),(x,16.6,.08)],(0,0,1),sh(t,.93),'pierre')
    S.box(1631.6,1636.2,4.4,4.6,0,.9,t); S.box(1631.6,1636.2,5.35,5.5,.7,.9,t); [S.cyl(x,4.6,5.35,.8,.07,t,'pierre',6) for x in np.arange(1631.8,1636.1,.26)]
# pignons visibles
GABLE=[(294,1,12,8.3,(190,178,154)),(430,-1,11,11.4,(224,200,160)),(471,1,11,11.4,(224,200,160)),(342.5,-1,12,21.2,(210,166,128)),(376,1,14,20.4,(214,188,168)),(538,-1,13,17.3,(218,172,130)),(575.4,-1,9,20.2,(216,200,176)),(559.9,-1,9,20,(226,202,158)),(591.3,1,9,20.2,(216,200,176)),(605.9,-1,9,20.6,(142,96,78)),(648.6,1,16,20.6,(142,96,78)),(662.6,-1,12,16.1,(222,202,178)),(682.8,-1,9,17.9,(222,196,174)),(691.1,1,9,17.9,(222,196,174)),(735.7,-1,14,22.8,GH),(782,1,14,23.4,GH),(794,-1,9,9.3,(224,178,136)),(805.3,1,9,9.3,(224,178,136)),(806.8,-1,14,15,(70,74,76)),(824.8,-1,14,22.3,(70,74,76)),(865.2,1,14,22.3,(70,74,76)),(875,-1,10,22.4,(216,206,194)),(904,1,14,22.4,(216,206,194)),(1277.6,-1,17,30.5,(218,212,200)),(1317.2,1,17,30.5,(218,212,200)),(1324.2,-1,17,30.5,(218,212,200)),(1363.7,1,17,30.5,(218,212,200)),(1627.2,-1,9,18,(210,203,190)),(1584,-1,8,9,(210,203,190)),(1640.7,1,12,18,(206,190,170)),(1073,-1,15,27.3,(120,108,98)),(1112.6,1,15,27.3,(120,108,98)),(1121,-1,16,30.1,(186,178,164)),(1169.6,1,16,30.1,(186,178,164)),(1374.2,-1,14,28.6,(200,194,186)),(1424.6,1,14,28.6,(200,194,186))]
for a,b_ in((929.1,946.8),(962.7,985.2),(998.5,1017.2),(1027.7,1051)): GABLE+=[(a,-1,14,22.2,(234,229,219)),(b_,1,14,22.2,(234,229,219))]
def lateral(S,s,sg,pr,H,c):
    "mur de côté : enduit, avec des baies pour les immeubles d'angle isolés"
    X,Z_,tx,tz=[v[0] for v in frame(G,np.array([s]))]; ff='serigraphie' if c==(120,128,134) else 'nervure' if c[0]<80 else 'beton' if c==GH or c[0]==c[1]+6 else 'enduit'; L0=S.lat
    n=max(2,int(pr/3)); et=np.arange(4.8,H-2,3.35); isole=s in(376,538,662.6,805.3,794,929.1,946.8,962.7,985.2,998.5,1017.2,1027.7,1051,1277.6,1317.2,1324.2,1363.7,1373.2,1424.6,1121,1169.6,1073,1112.6,904,648.6)
    ys=[-.8]; D=[-pr*i/n for i in range(n+1)]
    for i in range(n):
        d0,d1=D[i],D[i+1]
        if not isole or H<10: S.poly([(s,-.8,d0),(s,-.8,d1),(s,H,d1),(s,H,d0)],(sg,0,0),c,ff); continue
        a,b=d0-1.0,d1+1.0; S.poly([(s,-.8,d0),(s,-.8,d1),(s,et[0],d1),(s,et[0],d0)],(sg,0,0),c,ff)
        for j,u in enumerate(et):
            v=u+1.75; w=et[j+1] if j+1<len(et) else H; e=-.18*sg
            for q in(((d0,u),(a,u),(a,v),(d0,v)),((b,u),(d1,u),(d1,v),(b,v)),((d0,v),(d1,v),(d1,w),(d0,w))): S.poly([(s,h,d) for d,h in q],(sg,0,0),c,ff)
            S.seed+=1; S.poly([(s+e,h,d) for d,h in((a,u),(b,u),(b,v),(a,v))],(sg,0,0),(40,46,50),'verre' if S.R.random()<.6 else 'rideau',(S.seed*37%127)/127)
            for (p,q_),no in((((a,u),(b,u)),(0,1,0)),(((a,v),(b,v)),(0,-1,0)),(((a,u),(a,v)),(0,0,-1)),(((b,u),(b,v)),(0,0,1))): S.poly([(s,p[1],p[0]),(s,q_[1],q_[0]),(s+e,q_[1],q_[0]),(s+e,p[1],p[0])],no,sh(c,.8),'pierre')
if __name__=='__main__':
    S=Bati(); M={}
    for a,b_,f in Z:
        k0=len(S.P); S.debut(a,b_); g=S.g; f(S,a,b_)
        for q in GABLE:
            if (q[0] in(a,b_) or a==426.5 and q[0] in(430,471)) and not any(q[0] in(x,y) and x!=a and q[1]*(((x+y)/2)-q[0])<0 and False for x,y,_ in Z):
                if (q[1]<0)==(q[0]==a) or q[0] in(430,471): L=float(latp(np.array([q[0]+(.02 if q[1]<0 else -.02)]))[0]); S.lat=lambda s,L=L:np.full(np.shape(np.atleast_1d(s)),L); lateral(S,*q)
        # façade longue : rangée par tronçon de 100 m
        T=sum(len(i) for i in S.I[k0:]); print(f'{a:.0f}-{b_:.0f}',T,round(g,2),end=' | ',flush=True)
        for j in range(k0,len(S.P)): M.setdefault(int((a+b_)/2//100),[]).append(j)
    import imm_rue; imm_rue.tout(S,M)
    tot=0
    for c,J in sorted(M.items()):
        v=np.concatenate([S.P[j] for j in J]);n=np.concatenate([S.N[j] for j in J]);col=np.concatenate([S.C[j] for j in J]); o=0; I=[]
        for j in J: b0=S.I[j].min(); I.append(S.I[j]-b0+o); o+=len(S.P[j])
        i=np.concatenate(I); lo=v.min(0);ex=(v.max(0)-lo).clip(1e-3);nv=len(v);p=np.zeros((nv,4),np.uint16);p[:,:3]=np.round((v-lo)/ex*65535); n3=n[:,:3]*ex; n3/=np.linalg.norm(n3,axis=1,keepdims=True)+1e-12; nn=np.zeros((nv,4),np.int8);nn[:,:3]=np.round(n3*127);nn[:,3]=np.round(np.clip(n[:,3],0,1)*127)
        open(OUT+f'i{c}.bin','wb').write(np.array([nv,i.size],np.uint32).tobytes()+np.r_[lo,ex].astype('<f4').tobytes()+p.tobytes()+nn.tobytes()+col.astype(np.uint8).tobytes()+i.astype(np.uint16 if nv<65536 else np.uint32).tobytes()); tot+=i.size//3; print('\n',c,nv,i.size//3,end='')
    print('\ntotal',tot)
