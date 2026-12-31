# Croix-Luizet → viaduc du Rhône → péage du périphérique nord → tunnel de Caluire : bâtiments (BD TOPO, hauteurs LiDAR), ponts, murs, gares de péage
# d'après photos de rue (Panoramax / IGN, Licence Ouverte, 2020 et 2026) et mesures (photomaillage, orthophoto 5 cm)
src=open('imm_soie.py').read(); exec(src[:src.index("if __name__=='__main__':")])
STR=(150,146,138)
def strie(S,L,H,st):
    "bâtiment d'exploitation du péage : béton clair, bandes de brique, fenêtres carrées"
    m=(196,194,186); S.box(0,L,-1.5,H,-.02,.02,m,'beton',cot=0); n=max(1,round(L/5.4))
    for y in np.arange(1.2,H-.4,1.45): S.box(0,L,y,y+.14,.02,.05,(150,96,82),'peint',cot=0,bas=0,haut=0)
    for i in range(n):
        x=(i+.5)*L/n
        for y in((1.6,3.0),(4.3,5.6)):
            if y[1]<H-.4 and S.R.random()<.8: S.box(x-.75,x+.75,y[0],y[1],-.05,.07,(44,54,62),'verre'); 
    S.box(0,L,H-.2,H+.25,0,.25,(206,206,200),'metal',cot=0)
L_={127:(dict(fac=strie,toit='plat',ctoit=(214,216,214),tech=1),7.2),130:(dict(fac=strie,toit='plat',ctoit=(206,208,206)),6.2),131:(dict(fac=garage,mur=(196,198,196),toit='plat',ctoit=(214,214,210)),4.2),115:(dict(fac=garage,mur=(186,188,186),toit='plat',ctoit=(206,208,208)),5.),133:(dict(fac=strie,toit='plat',ctoit=(206,208,206)),3.8),
 0:(T16(mur=(236,226,190)),None),9:(T16(mur=(236,226,190)),None),13:(T16(mur=(232,222,186)),None),19:(T16(mur=(236,228,206)),None),22:(T16(mur=(236,228,206)),None),59:(T16(mur=(230,220,200)),None),71:(T16(mur=(226,216,196)),None),
 123:(dict(fac=etages,mur=(196,196,190),et=3.7,toit='plat',ctoit=(120,118,112),tech=4),None),126:(dict(fac=etages,mur=(176,176,170),et=3.7,toit='plat',ctoit=(112,110,106),tech=5),None),128:(dict(fac=etages,mur=(110,112,114),et=3.7,toit='plat',ctoit=(96,96,94),tech=3),None),129:(dict(fac=etages,mur=(206,206,200),et=3.7,toit='plat',ctoit=(96,96,94),tech=3),None),
 83:(dict(fac=etages,mur=(120,122,124),et=3.6,toit='plat',ctoit=(150,150,146),tech=3),None),86:(dict(fac=tole,mur=(206,208,204),toit='plat',ctoit=(170,170,164),tech=4),None)}
for _i in(89,94,104): L_[_i]=(dict(fac=garage,mur=(176,174,164),toit='plat',ctoit=(132,122,104),tech=3),None)
TUB=(66,104,122); BLANC=(236,238,236)
if __name__=='__main__':
    S=Bati(); M={}; E=[]; PREM,DERN=210,248
    def lot(s0,k0): [M.setdefault(int(np.clip(s0//100,PREM,DERN)),[]).append(j) for j in range(k0,len(S.P))]
    nb=0
    for i,o in enumerate(BL):
        if min(o['s'])>24560: continue
        q=L_.get(i) or auto(i,o)
        if not q: continue
        st,H=q; k0=len(S.P); cote=1 if np.mean(o['l'])>0 else -1; h=H or max(3.2,Hb(o,60))
        if st['fac'] is garage: h=max(4.,h)
        try: P,g,_=batir2(S,o,dict(st),h,cote)
        except Exception as e: print('KO',i,e); continue
        E.append((P,g,h)); lot(float(np.mean(o['s'])),k0); nb+=1
    print(nb,'bâtiments')
    yS=lambda s:float(T_['hS'][int(s)]); yN=lambda s:float(T_['hN'][int(s)]); br=lambda s:float(T_['BR'][int(s)]); no=lambda s:float(T_['NO'][int(s)])
    B1,B2,B3=(150,146,136),(134,130,120),(166,160,148)
    I=lambda P: (lambda s: float(np.interp(s,[p[0] for p in P],[p[1] for p in P])))
    def mur(L,y0,y1,c=B1,f='beton',cote=-1,pas=8.,tr=40.,strie=0):
        "ruban découpé par tronçons du jeu ; strie : bandes horizontales en creux"
        L=[tuple(map(float,q)) for q in L]; a,b=L[0][0],L[-1][0]; fl=lambda x:float(np.interp(x,[p[0] for p in L],[p[1] for p in L]))
        for s in np.arange(a,b,tr):
            e=min(b,s+tr); k0=len(S.P); q=[(x,fl(x)) for x in np.unique(np.r_[s,[p[0] for p in L if s<p[0]<e],e])]; ruban(S,q,y0,y1,c,f,cote,pas)
            if strie:
                for x0,x1 in zip(np.arange(s,e-.1,8.),np.r_[np.arange(s+8,e-.1,8.),e]):
                    p0,p1=Wsl(x0,fl(x0)+cote*.03),Wsl(x1,fl(x1)+cote*.03); u=p1-p0; n_=np.array([-u[1],u[0]])/np.hypot(*u); n_=n_ if n_@(Wsl(x0,fl(x0)+cote*5)-p0)>0 else -n_; g=min(yS(x0),yS(x1))
                    for y in np.arange(1.0,9,1.15):
                        if g+y+.12<min(y1(x0),y1(x1))-.15: monde(S,[pt3(p0,g+y),pt3(p1,g+y),pt3(p1,g+y+.13),pt3(p0,g+y+.13)],strie,'peint',(n_[0],0,n_[1]))
            lot((s+e)/2,k0)
    TOP=dict(V20=[13.04,13.25,13.3,13.31,13.3,13.27,13.16],V21=[14.4,14.3,14.25,14.04,13.85,13.66,13.47,13.23,12.95],V22=[15.7,15.93,16.17,16.4,16.62,16.85,17.1,17.24,17.38],V23=[12.19,12.12,11.99,11.96,11.77,11.56,11.41,11.27,11.13],V24=[12.07,11.94,11.79,11.58,11.39,11.25,11.1,10.96,10.88],V25=[11.1,11.15,11.28,11.37,11.43,11.16,10.93,10.73,10.49],V26=[9.36,10.04,10.77,11.28,11.89,12.42,12.9,13.26,13.51],V27=[15.6,15.78,15.92,16.07,16.23,16.4,16.56,16.82,17.13],V28=[11.95]*3+[12.]*4,V29=[10.88,10.78,10.71,10.53,10.22])
    APP=dict(V20=[(21836,-.6),(21835,17.8)],V21=[(22326,-.8),(22331,18.6)],V22=[(23440,-.2),(23421,18.4),(23460,-17)],V23=[(23620,-.2),(23624,-19),(23623,20)],V24=[(23690,-.2),(23686,-21)],V25=[(24130,-.9),(24123,11.8)],V26=[(24224,-10.5),(24200,11)],V27=[(24463,-.6)],V28=[(24502,-.6)])
    for k,(A,B) in PD.NV.items():
        k0=len(S.P); ep={'V20':1.0,'V21':1.0,'V29':.7,'V27':1.5,'V28':1.4,'V22':1.7}.get(k,1.2); bleu=k in('V20','V21')
        tablier(S,PD.nv(k),TOP[k],ep,cor=.35 if bleu else .7,rail='garde' if k in('V22','V25','V26') else None,lignes=((.5,.14,1),) if k not in('V28','V29') else ())
        A_,B_=np.array(A,float),np.array(B,float); n=24; ra,rb=resample(A_,n),resample(B_,n); mi=(ra+rb)/2; m0=float(np.mean(mi[:,0])); yy=lambda j:float(np.interp(j/n,np.linspace(0,1,len(TOP[k])),TOP[k]))
        if bleu:   # poutre de rive et garde-corps peints en bleu
            for R_ in(ra,rb):
                for j in range(n):
                    p,q=Wsl(*R_[j]),Wsl(*R_[j+1]); u=q-p; nn=np.array([-u[1],u[0]])/np.hypot(*u); c_=(ra[j]+rb[j])/2; nn=nn if nn@(p-Wsl(*c_))>0 else -nn; p2,q2=p+nn*.06,q+nn*.06
                    for h0,h1,cc in((-1.0,.1,(52,72,140)),(.35,.5,(58,84,168)),(.62,.74,(58,84,168)),(.88,1.0,(58,84,168)),(1.12,1.28,(64,92,180))):
                        for sg in(1,-1): monde(S,[pt3(p2,yy(j)+h0),pt3(q2,yy(j+1)+h0),pt3(q2,yy(j+1)+h1),pt3(p2,yy(j)+h1)],cc,'metal',(nn[0]*sg,0,nn[1]*sg))
        if k=='V28':   # voie ferrée : poteaux caténaires
            for l_ in(-14,14): rep(S,24495.5,l_); S.g=0; S.box(-.15,.15,11.8,19.4,-.15,.15,(120,124,126),'metal'); S.seg=None; rep(S,24510,l_); S.g=0; S.box(-.15,.15,11.8,19.4,-.15,.15,(120,124,126),'metal'); S.seg=None
        for s,l in APP.get(k,()):
            j=np.hypot(mi[:,0]-s,(mi[:,1]-l)).argmin(); y=yy(j)-ep+.05; u=np.array(Wsl(s+1,l))-np.array(Wsl(s,l)); large={'V27':(9.,.5),'V28':(8.,.5),'V23':(3.6,.55),'V24':(3.6,.55),'V22':(1.3,.8)}.get(k,(1.6,.5)); pile(S,*Wsl(s,l),u,y,large,large[0]*(1.0 if large[0]>3 else 1.25))
        lot(m0,k0)
    # giratoire : murs de culée striés entre les chaussées ; approches en tranchée
    GRB=(96,112,120); BRQ=(150,92,78)
    for x,l0,l1,y1,sg in((23616.6,9.9,10.6,11.2,1),(23617.4,-9.6,-8.6,11.2,1),(23622.,18.8,24,10.6,1),(23696.4,9.8,10.8,10.6,-1)):
        k0=len(S.P); ruban(S,[(x,l0),(x+.1*sg,l1)],lambda s:4.6,lambda s:y1,B3); lot(x,k0)
    mur([(23690,10.45),(23800,10.4)],lambda s:yS(s)-.6,I([(23690,11.7),(23720,11.7),(23750,10.3),(23780,8.1),(23800,6.9)]),B3,strie=GRB)
    mur([(23688,-9.1),(23790,-9.4)],lambda s:yS(s)-.6,I([(23688,11.6),(23720,11.4),(23750,9.6),(23778,7.6),(23790,6.8)]),B3,cote=1,strie=GRB)
    for s0,s1,l0,l1 in((23600,23616,10.3,10.1),):   # raccord côté amont
        mur([(s0,l0),(s1,l1)],lambda s:yS(s)-.4,I([(s0,yS(s0)+.9),(s1,yS(s1)+1.6)]),B3)
    # mur circulaire sous le giratoire (chaussée latérale)
    ar=[(23656.2+38.*np.cos(np.radians(a)),1+29.*np.sin(np.radians(a))) for a in np.linspace(140,52,12)]
    k0=len(S.P)
    for p,q in zip(ar[:-1],ar[1:]):
        a_,b_=Wsl(*p),Wsl(*q); u=b_-a_; n_=np.array([-u[1],u[0]])/np.hypot(*u); n_=n_ if n_@(Wsl(23656,1)-a_)>0 else -n_
        monde(S,[pt3(a_,5.2),pt3(b_,5.2),pt3(b_,11.),pt3(a_,11.)],(176,166,148),'beton',(n_[0],0,n_[1]))
        for y in np.arange(6.2,10.6,1.1): monde(S,[pt3(a_+n_*.04,y),pt3(b_+n_*.04,y),pt3(b_+n_*.04,y+.13),pt3(a_+n_*.04,y+.13)],GRB,'peint',(n_[0],0,n_[1]))
    lot(23656,k0)
    # sous les deux ponts de Saint-Clair : béton strié de brique ; entrée du tunnel
    mur([(24108,12.9),(24135,11.6)],lambda s:yS(s)-.5,lambda s:10.0,B3,strie=BRQ); mur([(24112,-3.2),(24140,-3.0)],lambda s:yS(s)-.5,lambda s:10.0,B3,cote=1,strie=BRQ)
    mur([(24195,11.2),(24212,10.9)],lambda s:yS(s)-.5,lambda s:10.8,B3,strie=BRQ)
    mur([(24426,14.0),(24440,14.),(24516,13.8)],lambda s:yS(s)-.6,I([(24426,5.6),(24438,7.),(24450,7.6),(24476,8.),(24492,8.6),(24516,10.6)]),B3,strie=BRQ)
    mur([(24452,-9.1),(24516,-8.8)],lambda s:yN(s)-.6,I([(24452,7.6),(24476,8.),(24516,10.6)]),B3,cote=1,strie=BRQ)
    mur([(24450.,16.2),(24476,16.4)],lambda s:6.,lambda s:14.6,B2)
    # viaduc du Rhône : corniche, sous-face, piles
    for a in np.arange(22650.,23145,16.5):
        k0=len(S.P); b=min(a+16.5,23145.)
        for l,sg in((13.35,1),(-11.6,-1)):
            p,q=Wsl(a,l),Wsl(b,l); u=q-p; n_=np.array([-u[1],u[0]])/np.hypot(*u); n_=n_ if n_@(Wsl(a,l+sg*4)-p)>0 else -n_; ya,yb=(yS(a),yS(b)) if sg>0 else (yN(a),yN(b))
            monde(S,[pt3(p,ya-.62),pt3(q,yb-.62),pt3(q,yb+.12),pt3(p,ya+.12)],(176,172,160),'beton',(n_[0],0,n_[1])); l2=l-sg*1.6; p2,q2=Wsl(a,l2),Wsl(b,l2)
            monde(S,[pt3(p,ya-.62),pt3(q,yb-.62),pt3(q2,yb-.8),pt3(p2,ya-.8)],(120,116,106),'beton',(0,-1,0)); monde(S,[pt3(p2,ya-.8),pt3(q2,yb-.8),pt3(q2,yb-2.6),pt3(p2,ya-2.6)],(146,142,130),'beton',(n_[0],0,n_[1]))
            l3=l-sg*.25; e0=.95; pi,qi=Wsl(a,l3-sg*e0),Wsl(b,l3-sg*e0); pp,qq=Wsl(a,l),Wsl(b,l); monde(S,[pt3(pi,ya+.1),pt3(qi,yb+.1),pt3(qq,yb+.12),pt3(pp,ya+.12)],(168,162,148),'beton',(0,1,0))
        p,q,p2,q2=Wsl(a,11.75),Wsl(b,11.75),Wsl(a,-10),Wsl(b,-10); monde(S,[pt3(p,yS(a)-2.6),pt3(q,yS(b)-2.6),pt3(q2,yS(b)-2.6),pt3(p2,yS(a)-2.6)],(104,100,92),'beton',(0,-1,0)); lot((a+b)/2,k0)
    for s in np.arange(22686.,23130,55.):
        k0=len(S.P)
        for l in(6.4,-5.6): u=np.array(Wsl(s,l+1))-np.array(Wsl(s,l)); pile(S,*Wsl(s,l),u,yS(s)-2.55,(3.2,.8),3.6)
        lot(s,k0)
    # ---- gares de péage : toiture blanche, charpente tubulaire bleu-vert, îlots, cabines, automates
    def tube(p,q,r=.09,c=TUB):
        p,q=np.array(p,float),np.array(q,float); d=q-p; L=np.linalg.norm(d); d/=L; a=np.cross(d,[0,1,0]); a=a/np.linalg.norm(a) if np.linalg.norm(a)>1e-3 else np.array([1.,0,0]); b=np.cross(d,a)
        for n in(a,b,-a,-b): t=np.cross(d,n); V=[p+n*r-t*r,q+n*r-t*r,q+n*r+t*r,p+n*r+t*r]; monde(S,[tuple(v) for v in V],c,'metal',tuple(n))
    W3=lambda s,l,y:(Wsl(s,l)[0],y,Wsl(s,l)[1])
    def halle(s0,s1,l0,l1,bis,g,h0,h1,cols,pas=4.2):
        "toit plat entre deux abscisses, fermes tubulaires en travers de la route"
        sk=lambda l:np.interp(l,(l0,l1),(0,bis))
        L=np.linspace(l0,l1,max(2,int(round((l1-l0)/pas)))+1)
        for a,b in zip(L[:-1],L[1:]):
            k0=len(S.P); A,B,C,D_=(s0+sk(a),a),(s1+sk(a),a),(s1+sk(b),b),(s0+sk(b),b)
            monde(S,[W3(*A,g+h1),W3(*B,g+h1),W3(*C,g+h1),W3(*D_,g+h1)],BLANC,'peint',(0,1,0)); monde(S,[W3(*A,g+h1-.4),W3(*B,g+h1-.4),W3(*C,g+h1-.4),W3(*D_,g+h1-.4)],(226,212,182),'nervure',(0,-1,0))
            for x in(s0,s1,(s0+s1)/2):   # membrures et diagonales
                xa,xb=x+sk(a),x+sk(b); m_=(a+b)/2; xm=x+sk(m_); tube(W3(xa,a,g+h0),W3(xb,b,g+h0),.12); tube(W3(xa,a,g+h1-.55),W3(xb,b,g+h1-.55),.1); tube(W3(xa,a,g+h0),W3(xm,m_,g+h1-.55),.07); tube(W3(xm,m_,g+h1-.55),W3(xb,b,g+h0),.07)
            tube(W3(s0+sk(a),a,g+h0),W3(s1+sk(a),a,g+h0),.07); tube(W3(s0+sk(a),a,g+h1-.55),W3(s1+sk(a),a,g+h1-.55),.07)
            for x,sg in((s0,-1),(s1,1)):
                p,q=Wsl(x+sk(a),a),Wsl(x+sk(b),b); v=np.array(Wsl(x+1,a))-np.array(Wsl(x,a)); monde(S,[pt3(p,g+h1-.45),pt3(q,g+h1-.45),pt3(q,g+h1+.02),pt3(p,g+h1+.02)],(158,166,170),'metal',(v[0]*sg,0,v[1]*sg))
            lot(s0,k0)
        for c in cols:
            k0=len(S.P)
            for x in(s0+1.2,s1-1.2):
                x_=x+sk(c); tube(W3(x_,c,g-.3),W3(x_,c,g+h0),.17); 
            tube(W3(s0+1.2+sk(c),c,g+2.6),W3(s1-1.2+sk(c),c,g+2.6),.08); tube(W3(s0+1.2+sk(c),c,g+2.6),W3(s1-1.2+sk(c),c,g+h0),.07); lot(s0,k0)
    g=yS(23988); halle(23981.4,23998.,-37.,25.8,-1.4,g,7.4,10.9,(-36,-27,-19,-11.6,-3.1,8.7,17.4,24.4))
    halle(24338.4,24355.,9.7,33.2,0,yS(24346),7.2,10.8,(10.4,19,27.4,32.8)); halle(24338.4,24355.,-31,-9.1,0,yS(24346),7.2,10.8,(-30.5,-22,-9.8))
    # passerelle de service en treillis au-dessus de la chaussée
    k0=len(S.P); gy=yS(24346)
    for a,b in zip(np.arange(-9.1,9.6,1.87)[:-1],np.arange(-9.1,9.6,1.87)[1:]):
        for x in(24344.6,24348.4):
            for h in(6.6,8.9): tube(W3(x,a,gy+h),W3(x,b,gy+h),.09)
            tube(W3(x,a,gy+6.6),W3(x,(a+b)/2,gy+8.9),.06); tube(W3(x,(a+b)/2,gy+8.9),W3(x,b,gy+6.6),.06)
        monde(S,[W3(24344.6,a,gy+6.72),W3(24348.4,a,gy+6.72),W3(24348.4,b,gy+6.72),W3(24344.6,b,gy+6.72)],(120,126,126),'metal',(0,1,0)); monde(S,[W3(24344.6,a,gy+6.7),W3(24348.4,a,gy+6.7),W3(24348.4,b,gy+6.7),W3(24344.6,b,gy+6.7)],(84,90,92),'metal',(0,-1,0))
    lot(24346,k0)
    ROU=(196,44,40); BLC2=(232,232,228); GRI2=(142,146,148)
    def ilot(s0,c,g,sens=1,cab=1,larg=1.15,lg=36.,k_ab=0):
        "îlot : béton, musoir rouge et blanc, cabine, automate, borne ; s0 : début, sens de circulation"
        k0=len(S.P); d=sens; X=lambda x:s0+d*x
        def bte(x0,x1,l0,l1,y0,y1,c_,f='peint',**k):
            a,b=sorted((X(x0),X(x1))); rep(S,(a+b)/2,(l0+l1)/2); S.g=0; S.box(-(b-a)/2,(b-a)/2,g+y0,g+y1,-abs(l1-l0)/2,abs(l1-l0)/2,c_,f,**k); h_=abs(l1-l0)/2; L_=(b-a)/2; S.poly([(-L_,g+y0,-h_),(L_,g+y0,-h_),(L_,g+y1,-h_),(-L_,g+y1,-h_)],(0,0,-1),c_,f); S.seg=None
        w=larg/2; bte(5,lg,c-w,c+w,-.1,.2,(172,168,158),'beton')
        # musoir en béton, bandes horizontales rouge, blanche, rouge
        for i in range(9):
            t=(i+1)/9; e_=.16+.40*t**.6; H_=.42+.63*t; x_=.7+i*.62
            for a_,b_,c_ in((0,.24,(176,172,162)),(.24,.5,ROU),(.5,.76,BLC2),(.76,1.,ROU)): bte(x_,x_+.62,c-e_,c+e_,H_*a_,H_*b_,c_)
            bte(x_,x_+.62,c-e_+.05,c+e_-.05,H_,H_+.03,(188,184,174),'beton')
        bte(6.28,11.5,c-.5,c-.36,.2,.95,(170,167,158),'beton'); bte(6.28,11.5,c+.36,c+.5,.2,.95,(170,167,158),'beton')
        if cab:
            bte(17.2,20.6,c-.56,c+.56,.2,.62,(150,154,156),'metal'); bte(17.2,20.6,c-.565,c+.565,.62,1.05,ROU); bte(17.2,20.6,c-.56,c+.56,1.05,2.2,(48,58,64),'verre')
            for x in(17.2,18.9,20.45): bte(x,x+.14,c-.58,c+.58,1.05,2.2,(176,178,178),'metal')
            bte(17.0,20.8,c-.64,c+.64,2.2,2.75,(150,154,156),'metal'); bte(17.8,20.,c-.5,c+.5,2.75,3.2,(128,132,134),'metal')
        # automate : armoire grise, deux façades rondes (voitures, poids lourds), coffre voisin
        AR=(128,134,140); bte(21.2,23.1,c-.44,c+.44,.2,2.95,AR,'metal'); bte(21.16,23.14,c-.47,c+.47,2.95,3.02,(168,172,174),'metal'); bte(20.3 if not cab else 20.85,21.1,c-.38,c+.38,.2,1.55,(140,145,150),'metal')
        for yc,rr in((1.18,.41),(2.3,.41)):
            lc=c-(d*-1)*.455; xc=22.55; n_=np.array(Wsl(X(xc),c+d*1.))-np.array(Wsl(X(xc),c)); n_/=np.hypot(*n_)
            for rr_,col,e in((rr,(74,80,86),0.),(rr-.05,(38,42,47),.012)):
                V=[W3(X(xc)+rr_*np.cos(a),c+d*(.455+e),g+yc+rr_*np.sin(a)) for a in np.linspace(0,2*np.pi,15)[:-1]]
                for q in range(1,13,2): monde(S,[V[0],V[q],V[q+1],V[min(q+2,13)]],col,'peint',(n_[0],0,n_[1]))
            for dx,dy,w_,h_,col in((-.12,.12,.2,.13,(150,190,210)),(.14,.1,.1,.18,(20,22,24)),(-.13,-.1,.16,.07,(236,236,232)),(.12,-.14,.14,.09,(206,48,40))):
                monde(S,[W3(X(xc)+dx-w_/2,c+d*.482,g+yc+dy-h_/2),W3(X(xc)+dx+w_/2,c+d*.482,g+yc+dy-h_/2),W3(X(xc)+dx+w_/2,c+d*.482,g+yc+dy+h_/2),W3(X(xc)+dx-w_/2,c+d*.482,g+yc+dy+h_/2)],col,'peint',(n_[0],0,n_[1]))
        # coffret rouge de la barrière, feu, mât d'éclairage
        bte(23.5,23.95,c-.2,c+.2,.2,1.12,ROU,'metal'); bte(23.45,24.,c-.24,c+.24,1.12,1.18,(120,30,28),'metal')
        bte(24.15,24.22,c-.035,c+.035,.2,1.75,(150,154,156),'metal'); bte(24.1,24.28,c-.16,c+.16,1.75,2.5,(24,26,28),'metal')
        bte(25.4,25.55,c-.075,c+.075,.2,6.2,(176,180,182),'metal'); bte(25.1,25.75,c-.3,c+.3,6.2,6.42,(200,203,204),'metal')
        for x in(12.4,14.4,16.4,24.6,26.6): bte(x,x+.07,c-.5,c-.43,.2,1.1,ROU,'metal'); bte(x,x+.07,c+.43,c+.5,.2,1.1,ROU,'metal')
        lot(s0,k0)
    ISL=[-7.4,-3.1,.3,4.3,8.7,13.,17.4,21.8]
    for i,c in enumerate(ISL): ilot(23966.,c,g,1,cab=i in(3,4,6,7),larg=1.2 if i else .8)
    for i,c in enumerate((-15.4,-19.6,-23.8,-28.)): ilot(24013.,c,g,-1,cab=i in(1,2,3))
    for i,c in enumerate((14.9,18.9,23.,27.4)): ilot(24324.,c,yS(24346),1,cab=i in(1,2,3),larg=1.1)
    for i,c in enumerate((-14.,-18.4,-23.,-27.4)): ilot(24369.,c,yN(24346),-1,cab=i in(1,2,3),larg=1.1)
    # tympan et dessus du tunnel de Caluire
    k0=len(S.P); a_,b_=Wsl(24515.6,-9.4),Wsl(24515.6,14.4); v=np.array(Wsl(24514,2))-np.array(Wsl(24516,2)); v/=np.hypot(*v); gp=yS(24515)
    monde(S,[pt3(a_,gp+5.7),pt3(b_,gp+5.7),pt3(b_,gp+8.6),pt3(a_,gp+8.6)],(140,134,122),'beton',(v[0],0,v[1]))
    for l0,l1 in((-14,-9.0),(13.8,20)): a_,b_=Wsl(24515.6,l0),Wsl(24515.6,l1); monde(S,[pt3(a_,gp-1),pt3(b_,gp-1),pt3(b_,gp+8.6),pt3(a_,gp+8.6)],(140,134,122),'beton',(v[0],0,v[1]))
    P_=[Wsl(24515.6,-16),Wsl(24515.6,22),Wsl(24560,30),Wsl(24560,-24)]; monde(S,[pt3(p,y) for p,y in zip(P_,(gp+8.5,gp+8.5,gp+10,gp+10))],(96,106,66),'enduit',(0,1,0)); lot(24516,k0)
    i=src.index("    # canal de Jonage, en contrebas"); tail=src[i:]
    tail=tail.replace("for c in range(194,210):","for c in range(222,235):").replace("(200 if c==194 else 0)","0").replace("(500 if c==209 else 0)","0").replace("min(q,21600)","min(q,24900)").replace(",18) for q",",14.5) for q").replace("np.full(len(pt_),.55)","np.full(len(pt_),-.42)").replace("range(179,210)","range(210,246)").replace("if z_.geom_type!='Polygon' or z_.area<40","if f_['properties'].get('nature')!='Ecoulement naturel' or z_.geom_type!='Polygon' or z_.area<40")
    import textwrap; T_x=textwrap.dedent(tail)
    T2=T_x.replace("B_=np.array([Wsl(min(q,24900),330) for q in k_]);","B_=np.array([Wsl(min(q,24900),330) for q in k_]);")
    for cote_ in(1,-1): exec(T2[:T2.index('# sol de secours')] if cote_>0 else T2[:T2.index('# sol de secours')].replace(',14.5) for q',',-12.5) for q').replace(',330) for q',',-330) for q'))
    exec(T2[T2.index('# sol de secours'):])
