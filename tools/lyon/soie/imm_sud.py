# La Mulatière → Oullins → Pierre-Bénite : immeubles, halles et usines sur leur emprise réelle (BD TOPO)
# allure, matériaux et percements relevés sur photos (Panoramax, Licence Ouverte) ; aucune enseigne
from imm import *
import shapely.geometry as sg, mapbox_earcut as ec
BL=json.load(open(D+'bati_sl.json'))
def seg(S,p,q): d=q-p; L=float(np.hypot(*d)); u=d/L; S.seg=(p,u,np.array([u[1],-u[0]])); return L
def baies(L,pas,marge=1.1): n=max(0,int((L-2*marge+pas*.35)//pas)); return [L/2+(i-(n-1)/2)*pas for i in range(n)]
def Wsl(s,l): X,Z,tx,tz=frame(G,np.array([float(s)])); return np.array([X[0]-tz[0]*l,Z[0]+tx[0]*l])
def ysl(s,l): p=Wsl(s,l); return float(val(SPL,p[:1],p[1:])[0])
def facade(S,L,H,st):
    R=S.R; hs=st.get('hs',3.6); he=st.get('et',3.0); C=baies(L,st.get('pas',2.7),st.get('marge',1.1)); n=max(0,int((H-hs-.5+.3)//he)); w,h=st.get('w',1.1),st.get('h',1.7); ap=st.get('allege',.9); T=[]; B=[]
    for j in range(n):
        for c in C: u=hs+j*he+ap; T.append((c-w/2,c+w/2,u,u+h)); B.append((c,w,u,u+h,j))
    rd=[]
    if st.get('rdc') and L>5:
        for c in baies(L,st.get('pasr',3.2)): rd.append((c-1.05,c+1.05,.1,hs-.55))
    so,m=st.get('socle',sh(st['mur'],.86)),st['mur']; fm,fs=st.get('fm','enduit'),st.get('fs','pierre')
    S.mur(0,L,-1.5,H,T+rd,lambda y:so if y<hs-.05 else m,lambda y:fs if y<hs-.05 else fm)
    for c,w_,u,v,j in B:
        if st.get('simple'):
            S.tableau(c-w_/2,c+w_/2,u,v,.18,m,fm); S.croisee(c-w_/2,c+w_/2,u,v,-.16,st.get('men',(228,228,222)),bat=st.get('bat',2),trav=()); S.box(c-w_/2-.06,c+w_/2+.06,u-.1,u,0,.08,st.get('trim',(214,208,194)))
            if R.random()<.35: S.q(c-w_/2,c+w_/2,v-(v-u)*R.uniform(.3,1),v,-.12,st.get('vol',(188,186,178)),'rideau')
            continue
        S.baie(c,w_,u,v,dict(mur=m,trim=st.get('trim',(232,228,218)),fmur=fm,lamb=0,men=st.get('men',(236,234,228)),**st.get('opt',{})))
    for r in rd: S.ouv(*r,R.choice(st['rdc']),so)
    if st.get('bande'): S.bandeau(0,L,hs-.05,st.get('trim',(232,228,218)))
def aveugle(S,L,H,st): S.mur(0,L,-1.5,H,[],lambda y:st.get('socle',sh(st['mur'],.86)) if y<st.get('hs',3.6)-.05 else st['mur'],lambda y:st.get('fs','pierre') if y<st.get('hs',3.6)-.05 else st.get('fm','enduit'))
def nappe(S,Q,y,c,f):
    Q=np.asarray(Q); I=ec.triangulate_float64(Q,np.array([len(Q)],np.uint32)).reshape(-1,3); V=np.c_[Q[:,0],np.full(len(Q),S.g+y),Q[:,1]]; d=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]])[:,1]; I=np.where((d<0)[:,None],I[:,::-1],I); S.P.append(V);S.N.append(np.tile([0,1,0,0],(len(V),1)));S.C.append(np.tile([*c,F[f]*16+8],(len(V),1)));S.I.append(I+S.k);S.k+=len(V)
def face(S,V,c,f,n=None):
    "polygone quelconque en coordonnées du monde (x, hauteur relative, z)"
    V=np.array([(p[0],S.g+p[1],p[2]) for p in V],float); m=np.cross(V[1]-V[0],V[2]-V[0]); m=m/(np.linalg.norm(m)+1e-9); n=np.array(n if n is not None else (0,1,0),float); av=m@n>0; m=m if av else -m; T=[(0,k,k+1) if av else (0,k+1,k) for k in range(1,len(V)-1)]
    S.P.append(V);S.N.append(np.tile([*m,0],(len(V),1)));S.C.append(np.tile([*c,F[f]*16+8],(len(V),1)));S.I.append(np.array(T)+S.k);S.k+=len(V)
def toits(S,P,H,st):
    t=st.get('toit','plat'); poly=sg.Polygon(P)
    if t=='plat': nappe(S,P,H-.35,st.get('ctoit',(128,124,118)),'beton'); return
    dep,ht,f,c=dict(tuile=(3.6,1.9,'tuile',(172,112,84)),zinc=(2.4,1.5,'nervure',(140,146,150)),fibro=(6,2.2,'nervure',(118,116,112)))[t]; c=st.get('ctoit',c); dep=st.get('dep',dep); ht=st.get('ht',ht)
    q=poly.buffer(-dep,join_style=2)
    if q.is_empty or q.geom_type!='Polygon': dep*=.5; ht*=.5; q=poly.buffer(-dep,join_style=2)
    if q.is_empty: nappe(S,P,H,c,f); return
    q=max(q.geoms,key=lambda g:g.area) if hasattr(q,'geoms') else q; Q=np.array(q.exterior.coords)[:-1]; nappe(S,Q,H+ht,c,f)
    for a,b in zip(P,np.roll(P,-1,0)):
        i,j=[int(np.argmin(((Q-x)**2).sum(1))) for x in(a,b)]; V=[(a[0],H,a[1]),(b[0],H,b[1]),(Q[j][0],H+ht,Q[j][1])]+([] if i==j else [(Q[i][0],H+ht,Q[i][1])]); face(S,V,c,f)
def bureau(S,L,H,st):
    "bardage et bandes vitrées filantes"
    m=st['mur']; hs=st.get('hs',1.2); he=st.get('et',3.3); hb=st.get('hb',1.5); T=[]; y=hs
    while y+hb<H-.5: T.append((.8,L-.8,y,y+hb)) if L>4 else None; y+=he
    S.mur(0,L,-1.5,H,T,m,st.get('fm','beton'))
    for a,b,u,v in T:
        S.tableau(a,b,u,v,.15,m,'beton'); S.vitre(a,b,u,v,-.15,'verre',st.get('verre',(42,56,66))); n=max(1,int((b-a)/1.4))
        for i in range(n+1): x=a+(b-a)*i/n; S.box(max(a,x-.03),min(b,x+.03),u,v,-.15,-.05,st.get('men',(196,200,202)),'peint',bas=0,haut=0)
def bardage(S,L,H,st):
    m=st['mur']; ba=st.get('bas'); 
    S.mur(0,L,-1.5,H,[],(lambda y:ba if y<1.4 else m) if ba else m,(lambda y:'beton' if ba and y<1.4 else st.get('fm','nervure')))
    if st.get('tete'): S.box(0,L,H-st.get('ht_',.9),H+.02,0,.06,st['tete'],'metal',cot=0)
    for x in np.arange(6,L-1,st.get('trame',6.)): S.box(x-.04,x+.04,0,H-.1,0,.05,sh(m,.8),'metal',bas=0,haut=0)
    if L>14 and S.v>-.2 and st.get('porte',1):
        for c in baies(L,st.get('pp',16),4)[:3]: S.box(c-2,c+2,0,min(4.2,H-1),0,.05,st.get('cp',(176,178,176)),'persienne'); S.box(c-2.12,c+2.12,min(4.2,H-1),min(4.2,H-1)+.14,0,.12,sh(m,.6),'metal')
        for c in baies(L,5.2,2): S.box(c-.8,c+.8,H-2.2,H-1.4,0,.03,(46,56,64),'verre') if st.get('jour') else None
def entrepot(S,L,H,st):
    "panneaux de béton à cadres, petites fenêtres, bandeau d'aérations (entrepôts d'Oullins)"
    m=st['mur']; T=[]; n=max(1,round(L/6.2)); w=L/n
    if S.v>-.3:
        for i in range(n): c=(i+.5)*w; T.append((c-.75,c+.75,H-3.4,H-2.1)) if i%2==0 else T.extend((c-1.7+k*.9,c-1.1+k*.9,2.6,3.2) for k in range(4))
    S.mur(0,L,-1.5,H,T,m,'beton')
    for t in T: S.tableau(*t,.12,m,'beton'); S.vitre(*t,-.12)
    for i in range(n):
        a,b=i*w+.25,(i+1)*w-.25; c=sh(m,1.12)
        for u,v in((H-4.3,H-1.0),): [S.box(*q,0,.05,c,'beton') for q in((a,b,v,v+.14),(a,b,u-.14,u),(a,a+.14,u,v),(b-.14,b,u,v))]
        if i%3==1 and S.v>0: S.box((a+b)/2+1.2,(a+b)/2+2.5,0,2.3,0,.05,(150,54,44),'peint')
    S.box(0,L,H-.3,H+.1,0,.12,sh(m,1.1),'beton',cot=0)
def halle(S,P0,d,larg,n,H,Hf,st):
    pass
def technicentre(S,o):
    "anciens ateliers ferroviaires : murs de moellon enduit, pilastres et arcs de brique, deux nefs à pignon"
    a=[(3413.2,36.3),(3586.0,57.9),(3582,91),(3409.8,94)]; g=S.g=ysl(3430,33); st=(150,142,128); br=(150,84,62); H=8.6; pt=[Wsl(*q) for q in a]; m1=(pt[0]*.5+pt[3]*.5); m2=(pt[1]*.5+pt[2]*.5)
    for q0,q1,p0,p1 in((pt[0],m1,pt[1],m2),(m1,pt[3],m2,pt[2])):
        L=seg(S,q0,q1); w0=(Wsl(3380,60)-q0)@S.seg[2]; 
        if w0<0: S.seg=(S.seg[0],S.seg[1],-S.seg[2])
        F_=14.2; c=L/2; pente=(F_-H)/c; T=[(c-1.9,c+1.9,6.2,11.4)]+[(x-.9,x+.9,5.6,9.4-abs(x-c)*0) for x in()]
        lat=[x for x in(c-9.5,c-6,c+6,c+9.5) if 1.5<x<L-1.5]
        # pignon : bandes de mur sous rampant
        S.mur(0,L,-1.5,H,[(x-.75,x+.75,5.2,7.8) for x in lat]+[(c-1.9,c+1.9,6.2,H)],st,'moellon')
        for x in lat: S.baie(x,1.5,5.2,7.8,dict(mur=st,trim=br,fmur='moellon',enc=.28,etat='o',lamb=0,men=(96,100,98),e=.2))
        for u,v in((0,c-1.9),(c+1.9,L)): 
            y=lambda x:H+min(x,L-x)*pente
            S.poly([(u,H,0),(v,H,0),(v,y(v),0),(u,y(u),0)] if y(u)>H+.01 and y(v)>H+.01 else ([(u,H,0),(v,H,0),(v,y(v),0)] if y(u)<=H+.01 else [(u,H,0),(v,H,0),(u,y(u),0)]),(0,0,1),st,'moellon')
        S.poly([(c-1.9,11.4,0),(c+1.9,11.4,0),(c+1.9,H+(c-1.9)*pente,0),(c,F_,0),(c-1.9,H+(c-1.9)*pente,0)],(0,0,1),st,'moellon')
        S.arche(c,1.9,9.5,11.4,st,br,'moellon',.4); S.croisee(c-1.9,c+1.9,6.2,11.4,-.35,(96,100,98),bat=6,trav=(.25,.5,.75)); S.tableau(c-1.9,c+1.9,6.2,9.5,.35,st,'moellon')
        for x in(.45,c-4,c+4,L-.45): S.box(x-.45,x+.45,-1.5,H+min(x,L-x)*pente-.4,0,.14,br,'appareil')
        for e in(-1,1):   # rampants : bande de brique et rive
            X0,X1=(0,c) if e<0 else (L,c); S.poly([(X0,H-.55,.1),(X1,F_-.55,.1),(X1,F_,.1),(X0,H,.1)],(0,0,1),br,'appareil'); S.poly([(X0,H,.35),(X1,F_,.35),(X1,F_+.16,.35),(X0,H+.16,.35)],(0,0,1),(120,122,122),'metal')
        S.seg=None; k0,k1=(q0+q1)/2,(p0+p1)/2
        n=12
        for i in range(n):
            f=lambda A,B,t:A+(B-A)*t; t0,t1=i/n,(i+1)/n; col=[(196,198,196),(190,192,190),(110,84,74),(112,86,76),(124,122,118),(128,126,122)][min(5,i//2)]
            for A,B in((q0,p0),(q1,p1)): a_,b_=f(A,B,t0),f(A,B,t1); c_,d_=f(k0,k1,t1),f(k0,k1,t0); face(S,[(a_[0],H-.1,a_[1]),(b_[0],H-.1,b_[1]),(c_[0],F_,c_[1]),(d_[0],F_,d_[1])],col,'nervure')
        for t in(.34,):  # lanterneau
            for sd in(-1,1): u=(p0-q0)/np.linalg.norm(p0-q0); no=np.array([-u[1],u[0]])*1.5*sd; A,B=f(k0,k1,t)+no,f(k0,k1,.98)+no; face(S,[(A[0],F_-.2,A[1]),(B[0],F_-.2,B[1]),(B[0],F_+1.1,B[1]),(A[0],F_+1.1,A[1])],(150,152,150),'persienne',(no[0],0,no[1])); C_,D_2=f(k0,k1,t),f(k0,k1,.98); face(S,[(A[0],F_+1.1,A[1]),(B[0],F_+1.1,B[1]),(D_2[0],F_+1.7,D_2[1]),(C_[0],F_+1.7,C_[1])],(122,120,116),'nervure')
    # long pan côté rue : travées à arc, trumeaux de brique
    L=seg(S,pt[0],pt[1]); 
    if (Wsl(3480,12)-pt[0])@S.seg[2]<0: S.seg=(S.seg[0],S.seg[1],-S.seg[2])
    n=26; w=L/n; T=[((i+.5)*w-1.5,(i+.5)*w+1.5,2.4,6.9) for i in range(n)]; S.mur(0,L,-1.5,H,T,st,'moellon')
    for i,t in enumerate(T):
        c=(t[0]+t[1])/2; S.arche(c,1.5,5.4,6.9,st,br,'moellon',.35,b=.35,n=7); S.croisee(t[0],t[1],t[2],t[3],-.3,(104,106,102),bat=4,trav=(.33,.66)); S.box(t[0]-.1,t[1]+.1,2.2,2.4,0,.12,(176,168,152)); S.box(i*w-.35,i*w+.35,-1.5,H-.3,0,.16,br,'appareil')
    S.box(0,L,H-.35,H+.05,0,.4,(170,162,146),'pierre',cot=0)
    L=seg(S,pt[1],pt[2]); 
    if (Wsl(3620,60)-pt[1])@S.seg[2]<0: S.seg=(S.seg[0],S.seg[1],-S.seg[2])
    S.mur(0,L,-1.5,H,[],st,'moellon'); [S.poly([(a_,H,0),(a_+L/2,H,0),(a_+L/4,14.2,0)],(0,0,1),st,'moellon') for a_ in(0,L/2)]; S.seg=None
    return np.array(pt)
def hotel(S,L,H,st):
    "hôtel : soubassement gris, façade blanche à travées brunes, fenêtres groupées à lames"
    bas,bl,br=(118,122,128),(226,226,220),(128,88,58); S.mur(0,L,-1.5,4.6,[(L*.42,L*.42+3,0,3.2)] if S.v>.5 and L>20 else [],bas,'beton')
    if S.v>.5 and L>20: S.q(L*.42,L*.42+3,0,3.2,-.1,(206,208,206),'persienne')
    n=max(1,round(L/7.4)); w=L/n; T=[]; et=[5.5+3.0*j for j in range(int((H-5.5)//3.0)+1) if 5.5+3.0*j+1.9<H]
    if L>9:
        for i in range(n):
            for u in et: T+= [(i*w+1.35,i*w+2.75,u,u+1.55),(i*w+3.0,i*w+4.4,u,u+1.55)]
    S.mur(0,L,4.6,H,T,bl,'enduit')
    for t in T: S.tableau(*t,.16,bl); S.vitre(*t,-.16); S.croisee(*t,-.14,(60,56,52),bat=2,trav=()); [S.box(t[0]+.05,t[1]-.05,t[2]+k*.3,t[2]+k*.3+.05,-.1,-.02,(74,66,60),'metal',bas=0) for k in range(1,5)]
    S.box(-.0,L,4.6,5.1,0,.22,br,'bois'); S.box(0,L,H-.5,H+.15,0,.22,br,'bois')
    for i in range(n+1): 
        if L>9: x=min(L-.45,max(.45,i*w)); S.box(x-.45,x+.45,5.1,H-.5,0,.2,br,'bois')
def hotelbas(S,L,H,st):
    a,b=(226,224,216),(206,176,154); n=max(1,round(L/3.4)); w=L/n; T=[((i+.5)*w-.6,(i+.5)*w+.6,3.1,4.2) for i in range(n)] if L>8 else []
    for i in range(max(1,n//5+1)): pass
    S.mur(0,L,-1.5,H,T,lambda y:a,'enduit'); 
    if L>18: S.box(L*.36,L*.58,-1.5,H+.35,0,.06,b,'enduit'); T=[t for t in T if not L*.35<(t[0]+t[1])/2<L*.59]
    for t in T: S.tableau(*t,.16,a); S.croisee(*t,-.15,(86,92,98),bat=1,trav=())
    for x in np.arange(0,L,1.6): S.box(x,x+.04,H+.1,H+1.0,-.1,-.06,(170,172,170),'metal')
    S.box(0,L,H+.98,H+1.03,-.1,-.05,(170,172,170),'metal')
def fresque(S,L,H,st):
    "atelier peint : ciel bleu et silhouettes claires, dessin original"
    R=random.Random(9)
    if S.v>.5: S.mur(0,L,-1.5,H,[],(206,200,188),'enduit'); return
    S.mur(0,L,-1.5,H,[],(96,140,178),'enduit'); x=0
    if S.v<-.4 and S.lon>-.4: return
    while x<L-.4:
        w=min(R.uniform(.9,2.6),L-x); h=H*R.uniform(.35,.92); S.poly([(x,-1.5,.012),(x+w,-1.5,.012),(x+w,h*R.uniform(.88,1),.012),(x,h,.012)],(0,0,1),(224,226,222),'enduit'); x+=w
    for i in range(18): a=L*(i+.5)/18; S.poly([(a-.03,-1.5,.02),(a+.03,-1.5,.02),(L/2+(a-L/2)*.35+.02,2.6,.02),(L/2+(a-L/2)*.35-.02,2.6,.02)],(0,0,1),(90,132,170),'enduit')
    if L>12: S.vitre(L*.22,L*.78,2.7,3.7,.03); [S.box(x,x+.06,2.7,3.7,.02,.07,(206,206,200),'peint') for x in np.arange(L*.22,L*.78,1.1)]
def feuillage(S,L,H,st):
    "bâtiment rouge à fresque végétale : trumeaux verts, allèges rouges (motif original)"
    ro,ve=(150,40,34),(58,92,56); R=random.Random(4); n=max(1,round(L/3.1)); w=L/n; T=[]
    for i in range(n):
        for u in(1.4,5.0,8.7,11.6): 
            if u+2.1<H: T.append((i*w+.7,i*w+w-.7,u,u+2.0))
    S.mur(0,L,-1.5,H,T if L>9 else [],lambda y:ro,'enduit')
    if L>9:
        for t in T: S.tableau(*t,.2,ro); S.croisee(*t,-.18,(214,210,200),bat=2,trav=(.6,)); 
    for i in range(n+1):
        if L<=9 or i%2==0: a=max(0,i*w-.62); S.q(a,min(L,a+(1.24 if L>9 else w)),-1.5,H,.012,ve,'enduit')
    for k in range(int(L*H*.55)):
        x,y=R.uniform(.2,L-.2),R.uniform(0,H-.4)
        if L>9 and not(min(abs(x-i*w) for i in range(0,n+1,2))<.75): continue
        r=R.uniform(.18,.5); a=R.uniform(0,3.1); c=R.choice([(84,128,72),(44,76,50),(116,152,92),(66,108,80)]); S.poly([(x-r*np.cos(a),y-r*np.sin(a),.02),(x+r*.3*np.sin(a),y-r*.3*np.cos(a),.02),(x+r*np.cos(a),y+r*np.sin(a),.02),(x-r*.3*np.sin(a),y+r*.3*np.cos(a),.02)],(0,0,1),c,'enduit')
    S.box(0,L,H-.05,H+.35,-.3,.1,(168,166,160),'beton',cot=0)
def courbe(S,L,H,st):
    "bureaux : mur-rideau de verre à fines trames vers la route, bandes ailleurs"
    if S.v>.1 or S.lon<-.5:
        n=max(1,round(L/1.5)); m=max(1,round(H/1.75)); S.mur(0,L,-1.5,.4,[],(176,178,176),'beton')
        for i in range(n):
            for j in range(m): S.q(L*i/n,L*(i+1)/n,.4+(H-.4)*j/m,.4+(H-.4)*(j+1)/m,-.03,S.R.choice([(74,96,112),(70,92,108),(80,102,116)]),'verre',S.R.choice([.30,.31,.32]))
        for i in range(n+1): x=L*i/n; S.box(max(0,x-.035),min(L,x+.035),.4,H,-.03,.06,(206,210,212),'metal',bas=0,haut=0)
        for j in range(m+1): y=.4+(H-.4)*j/m; S.box(0,L,y-.035,y+.035,-.03,.07,(206,210,212),'metal',cot=0)
        S.box(0,L,H,H+.9,-.02,.03,(168,184,194),'metal',cot=0)
    else: bureau(S,L,H,dict(mur=(222,222,218),hs=1.0,et=3.2,hb=1.4))
def tour_rouge(S,L,H,st):
    ro,cl=(162,62,52),(214,198,176); C=[L/2] if L<9 else baies(L,4.4,1.5); et=[1.0+2.75*j for j in range(int((H-1)//2.75))]; T=[(c-.6,c+.6,u,u+1.3) for c in C for u in et]; S.mur(0,L,-1.5,H,T,ro,'enduit')
    for t in T: S.baie((t[0]+t[1])/2,1.2,t[2],t[3],dict(mur=ro,trim=cl,fmur='enduit',enc=.24,etat='o',lamb=0,men=(236,236,232)))
    for x in(0,L-.45): [S.box(x,x+(.45 if k%2 else .62) if x==0 else x+.45,k*.55,k*.55+.5,0,.05,cl,'pierre',haut=0,bas=0) for k in range(int(H/.55))]
VX=dict(mur=(194,182,160),trim=(216,208,192),opt=dict(enc=.1,vol=(170,164,152),e=.2),pas=3.0,et=3.0,hs=3.7,w=1.05,h=1.65,socle=(172,160,140),toit='tuile',ht=1.7,bande=1)
VR=dict(VX,rdc=['v','p','r','v']); F1=dict(VX,simple=1); CR=dict(F1,mur=(214,198,166),et=3.05); RS=dict(F1,mur=(206,166,140)); BL_=dict(F1,mur=(224,220,208)); GS=dict(F1,mur=(178,174,166))
HG=dict(fac=bardage,mur=(150,152,152),toit='zinc',dep=8,ht=1.6,ctoit=(152,154,152)); BT=dict(fac=entrepot,mur=(176,164,148),ctoit=(96,96,96))
OLD=lambda s:dict(s,simple=1)
LISTE=[(5,dict(VX,hs=2.8,toit='tuile'),4.2),(6,dict(VR,mur=(196,180,164)),11.4),(8,VR,12.2),(11,dict(VR,mur=(190,178,158)),12.8),(14,dict(VR,mur=(206,196,176)),13.6),(15,VR,13.6),(16,dict(VR,mur=(200,186,164)),13.4),(20,dict(VR,mur=(186,176,160)),12.0),
 (7,F1,6.6),(9,F1,4.7),(10,F1,12),(3,dict(F1,mur=(214,208,194),toit='plat'),4.4),(23,CR,13.4),(22,dict(CR,mur=(204,190,160)),13.2),(24,dict(fac=fresque,mur=(96,140,178),ctoit=(170,172,170)),8.6),(25,dict(fac=fresque,mur=(96,140,178),ctoit=(110,102,96)),5.4),(26,dict(fac=feuillage,mur=(150,40,34)),12.2),(27,dict(fac=feuillage,mur=(150,40,34)),13.6),
 (28,dict(fac=bardage,mur=(160,150,140),porte=0,toit='plat',ctoit=(170,62,46)),4.7),(30,F1,8.6),(31,F1,8),(32,dict(F1,toit='plat'),4.8),(33,dict(F1,mur=(210,196,170)),11.6),(34,dict(fac=bardage,mur=(40,44,44),porte=0),3.9),(29,dict(CR,mur=(206,180,150)),14.6),(35,BL_,12.6),(36,dict(HG,mur=(168,166,160),fm='beton',toit='fibro',dep=10,ht=.8),5.4),
 (38,dict(F1,mur=(196,178,150)),15.4),(39,RS,15.4),(40,dict(HG,mur=(160,160,156)),6.4),(41,dict(GS,toit='tuile',ctoit=(168,104,80),et=2.8,hs=3),6.4),(43,CR,18),(44,dict(fac=hotel,mur=(226,226,220)),18.2),(45,GS,15.6),(48,dict(fac=hotelbas,mur=(226,224,216),ctoit=(92,92,92)),5.4),
 (49,dict(F1,mur=(178,158,138),toit='tuile',dep=8,ht=2,hs=5.2,rdc=None),7),(50,dict(HG,mur=(182,150,132),toit='fibro',ctoit=(142,70,62),dep=9,ht=1.6),5.8),(51,dict(HG,mur=(166,164,158),toit='fibro'),7),(52,dict(HG,mur=(170,166,156),toit='fibro',dep=3,ht=.8,porte=0),2.9),(53,dict(HG,mur=(170,166,156),toit='fibro',dep=3,ht=.8,porte=0),3.2),(54,dict(CR,hs=3,et=2.6),5.4),(55,dict(HG,mur=(176,176,172)),7),
 (56,dict(fac=courbe,mur=(222,222,218),ctoit=(126,130,132)),13.4),(57,dict(HG,mur=(116,112,104),jour=1,toit='plat',ctoit=(78,80,82),fm='beton'),8.2),(58,dict(fac=bardage,mur=(74,70,66),fm='bois',porte=0,toit='fibro',dep=5,ht=2.6,ctoit=(104,102,98)),5.2),(59,dict(fac=bardage,mur=(86,82,76),fm='bois',porte=0,toit='fibro',dep=3,ht=1.2),3.4),(60,dict(fac=bardage,mur=(86,82,76),fm='bois',porte=0,toit='fibro',dep=3,ht=1.4),3.6),
 (61,dict(HG,mur=(150,146,140),toit='fibro'),6.8),(62,dict(fac=entrepot,mur=(196,188,174),toit='zinc',dep=14,ht=2.6,ctoit=(214,216,214)),9.4),(65,dict(HG,mur=(196,192,184),toit='fibro',ctoit=(150,92,74)),8),(66,BT,9),(67,BT,10),(69,dict(HG,mur=(176,170,160)),4.9),(70,dict(HG,mur=(176,170,160)),5.4),(71,HG,5),(73,dict(HG,mur=(168,168,164)),9),
 (74,dict(HG,mur=(176,170,158),toit='fibro',ctoit=(140,64,52),dep=16,ht=1.4,jour=1),12.2),(77,dict(HG,mur=(206,208,206),toit='plat',ctoit=(180,186,194)),11),(83,dict(HG,porte=0),5),(85,dict(fac=bureau,mur=(214,212,204),et=3.4,hs=1.1),11.4),(86,dict(fac=bureau,mur=(196,190,178)),8.6),(87,dict(CR,hs=3),3.6),(88,dict(HG,mur=(186,172,150),jour=1),7.2),
 (89,dict(fac=tour_rouge,mur=(162,62,52),toit='tuile',dep=3.2,ht=1.3,ctoit=(158,92,72)),11.4),(90,dict(HG,mur=(156,150,138),tete=(34,34,36),toit='plat',ctoit=(120,122,122),jour=0),9.4),(91,dict(HG,mur=(170,170,166)),6.4),(92,dict(HG,mur=(104,108,112),tete=(84,88,92),toit='plat',ctoit=(168,170,170)),9.4),(93,dict(HG,mur=(104,108,112),toit='plat'),8.6),(94,dict(HG,mur=(166,168,168),toit='plat'),9.4)]
def batir(S,o,st,H):
    P=np.array(sg.Polygon(o['c']).simplify(.3).exterior.coords)[:-1]; pg=sg.Polygon(P)
    if pg.exterior.is_ccw: P=P[::-1]
    S.R=random.Random(int(o['s'][0]*7)); q=pg.buffer(2.0).exterior; y=[float(val(SPL,np.array([c[0]]),np.array([c[1]]))[0]) for c in [q.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,24)]]; S.g=float(np.percentile(y,30)); sm=float(np.mean(o['s'])); X,Z,tx,tz=[v[0] for v in frame(G,np.array([sm]))]; dr=np.array([-tz,tx])
    for a,b in zip(P,np.roll(P,-1,0)):
        if np.hypot(*(b-a))<.4: continue
        L=seg(S,a,b); m=(a+b)/2+S.seg[2]*.5
        if pg.contains(sg.Point(*m)): S.seg=(S.seg[0],S.seg[1],-S.seg[2])
        S.v=-float(S.seg[2]@dr); S.lon=float(S.seg[2]@np.array([tx,tz])); f=st.get('fac') or facade
        if S.v<-.55 and S.lon>-.3: aveugle(S,L,H,dict(st,fm=st.get('fm','enduit')) if 'fac' not in st else dict(mur=st['mur'],fm='beton',fs='beton',socle=st['mur']))
        elif f is facade and (L<=3.2 or S.lon>.75): aveugle(S,L,H,st)
        else: f(S,L,H,st)
        if st.get('toit') in('tuile','fibro','zinc'): S.box(-.2,L+.2,H-.3,H,0,.4,st.get('corn',(204,196,182)) if st.get('toit')=='tuile' else sh(st['mur'],.85),'pierre' if st.get('toit')=='tuile' else 'metal',cot=0)
        elif st.get('fac') not in(hotelbas,feuillage,courbe): S.box(0,L,H-.05,H+.12,-.35,.08,sh(st['mur'],.9),'beton',cot=0)
    S.seg=None; toits(S,P,H,st)
    if st.get('toit')=='tuile' and pg.area>90:   # souches de cheminée
        for k in range(1+int(pg.area/160)):
            c=pg.representative_point(); a=S.R.uniform(0,6.28); r=S.R.uniform(0,4); p=np.array([c.x+r*np.cos(a),c.y+r*np.sin(a)]); u=(P[1]-P[0])/np.linalg.norm(P[1]-P[0]); S.seg=(p,u,np.array([-u[1],u[0]])); S.box(-.9,.9,H+.3,H+3.2,-.3,.3,(168,120,92),'appareil'); S.box(-1,1,H+3.2,H+3.32,-.38,.38,(150,146,138),'beton'); [S.box(x-.12,x+.12,H+3.32,H+3.75,-.12,.12,(176,108,78),'peint') for x in(-.6,-.2,.2,.6)]; S.seg=None
    return P,S.g,H
# ---------- usine et ferroviaire ----------
def rep(S,s,l,a=0): p=Wsl(s,l); X,Z,tx,tz=[v[0] for v in frame(G,np.array([float(s)]))]; c,d=np.cos(a),np.sin(a); u=np.array([tx*c-tz*d,tx*d+tz*c]); S.seg=(p,u,np.array([u[1],-u[0]])); S.g=ysl(s,l)
def cuve(S,s,l,r,h,c,n=28,mat='metal',cercles=6,dome=.5):
    rep(S,s,l); S.cyl(0,-.5,h,0,r,c,mat,n); 
    for i in range(n): a,b=[2*np.pi*(i+k)/n for k in(0,1)]; S.poly([(r*np.cos(a),h,r*np.sin(a)),(r*np.cos(b),h,r*np.sin(b)),(0,h+dome,0)],(0,1,0),sh(c,.96),mat)
    for k in range(1,cercles): S.cyl(0,h*k/cercles-.04,h*k/cercles+.04,0,r+.05,sh(c,.86),mat,n)
    if r>4: S.cyl(0,h+.95,h+1.02,0,r+.02,(150,154,154),'metal',n); [S.box(r*np.cos(a)-.03,r*np.cos(a)+.03,h,h+1,r*np.sin(a)-.03,r*np.sin(a)+.03,(150,154,154),'metal',bas=0) for a in np.linspace(0,6.28,24)]
    S.seg=None
def poutre(S,a,b,w,c,f='metal'):
    "barre entre deux points locaux (s,h,d)"
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); d/=L; k=np.array([0,1,0]) if abs(d[1])<.9 else np.array([1,0,0]); u=np.cross(d,k); u/=np.linalg.norm(u); v=np.cross(d,u); q=[u*w/2+v*w/2,-u*w/2+v*w/2,-u*w/2-v*w/2,u*w/2-v*w/2]
    for i in range(4): m=q[i]+q[(i+1)%4]; S.poly([a+q[i],b+q[i],b+q[(i+1)%4],a+q[(i+1)%4]],tuple(m),c,f)
def charpente(S,s,l,nx,nz,ny,p=3.2,hy=4.,c=(112,74,62),app=1,a=0):
    rep(S,s,l,a); R=S.R=random.Random(int(s))
    for i in range(nx+1):
        for j in range(nz+1): poutre(S,(i*p,-.3,j*p),(i*p,ny*hy,j*p),.24,c)
    for y in range(1,ny+1):
        for i in range(nx+1): poutre(S,(i*p,y*hy,0),(i*p,y*hy,nz*p),.2,c)
        for j in range(nz+1): poutre(S,(0,y*hy,j*p),(nx*p,y*hy,j*p),.2,c)
        S.poly([(0,y*hy-.1,0),(nx*p,y*hy-.1,0),(nx*p,y*hy-.1,nz*p),(0,y*hy-.1,nz*p)],(0,1,0),(112,114,112),'persienne'); S.poly([(0,y*hy-.12,0),(nx*p,y*hy-.12,0),(nx*p,y*hy-.12,nz*p),(0,y*hy-.12,nz*p)],(0,-1,0),(80,82,80),'persienne')
        for j in(0,nz): [poutre(S,(0,y*hy+e,j*p),(nx*p,y*hy+e,j*p),.05,(196,180,70)) for e in(.55,1.05)]; poutre(S,(0,(y-1)*hy,j*p),(p,y*hy,j*p),.12,c)
        if app:
            for _ in range(2):
                x,z=R.uniform(.8,nx*p-.8),R.uniform(.8,nz*p-.8); r=R.uniform(.4,.9); h=R.uniform(1.6,3.2); S.cyl(x,(y-1)*hy+.1,(y-1)*hy+h,z,r,R.choice([(206,206,200),(180,186,186),(196,176,120)]),'metal',12)
    S.seg=None
def rack(S,L,h=5.5,c=(74,112,96),n=5):
    "pont de tuyaux le long d'une ligne (s,l)"
    q=[Wsl(*p) for p in L]; S.g=ysl(*L[0])
    for a,b in zip(q[:-1],q[1:]):
        LL=seg(S,a,b)
        for x in np.arange(0,LL,6.):
            for d in(-1,1): S.box(x-.1,x+.1,-.4,h+.9,d-.1,d+.1,c,'metal',bas=0,haut=0)
            for y in(h-.3,h+.7): S.box(x-.08,x+.08,y-.16,y,-1.1,1.1,c,'metal')
        for k in range(n): d=-.8+1.6*k/(n-1); r=[.13,.2,.09,.16,.11][k%5]; [S.box(0,LL,y,y+2*r,d-r,d+r,cc,'metal',cot=0) for y,cc in((h-.3,[(204,206,202),(190,194,192),(176,120,60),(206,208,206),(150,156,156)][k%5]),(h+.7,[(196,198,196),(210,210,206),(204,206,202),(120,140,128),(196,198,194)][k%5]))]
    S.seg=None
def wagon(S,s,l,a,c):
    rep(S,s,l,a); L=13.6; n=14; r=1.42; y=2.75
    P=[(y+r*np.cos(2*np.pi*i/n),r*np.sin(2*np.pi*i/n)) for i in range(n+1)]
    for (u,v),(p,q) in zip(P[:-1],P[1:]): S.poly([(-L/2,u,v),(L/2,u,v),(L/2,p,q),(-L/2,p,q)],(0,(u+p)/2-y,(v+q)/2),c,'metal'); [S.poly([(e*L/2,u,v),(e*L/2,p,q),(e*(L/2+.45),y,0)],(e,0,0),sh(c,.92),'metal') for e in(-1,1)]
    S.box(-L/2-1,L/2+1,1.0,1.3,-1.1,1.1,(52,52,54),'metal'); S.box(-.5,.5,y+r,y+r+.35,-.5,.5,sh(c,.8),'metal'); [S.box(-2.4,2.4,y+r+.05,y+r+.1,e-.03,e+.03,(150,150,146),'metal') for e in(-.7,.7)]
    for x in(-L/2+1.4,L/2-1.4):
        for w in(-.95,.95): S.box(x+w-.46,x+w+.46,.18,1.05,-.8,-.68,(58,50,46),'metal'); S.box(x+w-.46,x+w+.46,.18,1.05,.68,.8,(58,50,46),'metal')
    S.seg=None
def voie(S,L,ga=1.435):
    "voie ferrée : ballast, traverses, rails suivant la ligne (s,l)"
    q=sg.LineString(L); n=int(q.length/6)+1; T=[q.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]; W=[Wsl(*p) for p in T]; Y=nd.gaussian_filter1d(np.array([ysl(*p) for p in T]),2,mode='nearest')
    for i in range(n):
        S.g=0; LL=seg(S,W[i],W[i+1]); y0,y1=Y[i]+.12,Y[i+1]+.12
        S.poly([(0,y0,-1.5),(LL,y1,-1.5),(LL,y1,1.5),(0,y0,1.5)],(0,1,0),(122,112,98),'moellon'); [S.poly([(0,y0,e*1.5),(LL,y1,e*1.5),(LL,y1-.4,e*2.1),(0,y0-.4,e*2.1)],(0,1,e),(116,106,92),'moellon') for e in(-1,1)]
        for x in np.arange(.3,LL,1.2 if L[0][0]<4990 else .9): y=y0+(y1-y0)*x/LL; S.box(x-.13,x+.13,y,y+.1,-1.25,1.25,(96,86,74),'bois',bas=0)
        for e in(-ga/2,ga/2): S.poly([(0,y0+.26,e-.035),(LL,y1+.26,e-.035),(LL,y1+.26,e+.035),(0,y0+.26,e+.035)],(0,1,0),(176,172,166),'metal'); [S.poly([(0,y0+.08,e+k*.035),(LL,y1+.08,e+k*.035),(LL,y1+.26,e+k*.035),(0,y0+.26,e+k*.035)],(0,0,k),(108,78,58),'metal') for k in(-1,1)]
    S.seg=None
def pylone(S,s,l,h,a=.3,c=(150,156,158)):
    rep(S,s,l,a); b=h*.085; n=9; Y=[h*.98*(i/n)**.86 for i in range(n+1)]; R=[max(.55,b*(1-y/(h*.72))) for y in Y]
    for i in range(n):
        y0,y1,r0,r1=Y[i],Y[i+1],R[i],R[i+1]; Q0=[(-r0,-r0),(r0,-r0),(r0,r0),(-r0,r0)];Q1=[(-r1,-r1),(r1,-r1),(r1,r1),(-r1,r1)]
        for k in range(4):
            p,q,p1,q1=Q0[k],Q0[(k+1)%4],Q1[k],Q1[(k+1)%4]; poutre(S,(p[0],y0,p[1]),(p1[0],y1,p1[1]),.17,c); poutre(S,(p[0],y0,p[1]),(q1[0],y1,q1[1]),.09,c); poutre(S,(q[0],y0,q[1]),(p1[0],y1,p1[1]),.09,c); poutre(S,(p1[0],y1,p1[1]),(q1[0],y1,q1[1]),.09,c)
    for y,w in((h*.68,h*.17),(h*.8,h*.2),(h*.92,h*.14)):
        for e in(-1,1): poutre(S,(0,y,0),(e*w,y+.4,0),.16,c); poutre(S,(0,y+1.6,0),(e*w,y+.4,0),.12,c); S.cyl(e*w,y-1.5,y+.3,0,.12,(120,150,146),'verre',6)
    S.seg=None; return [(s,l,a,y,w) for y,w in((h*.68,h*.17),(h*.8,h*.2),(h*.92,h*.14))]
def usine(S):
    cuve(S,5153,58,6.3,24.4,(196,202,204)); [cuve(S,s,l,2.6,7.7,(150,186,160),20,cercles=3) for s,l in((5188.6,62.5),(5194.4,59.4),(5200,56.6))]; cuve(S,5304,110,5.5,20.4,(206,206,200)); cuve(S,5133,60.5,2.2,17,(206,176,112),16); cuve(S,5128,72,2.4,20,(214,204,176),16)
    for s,l,r in((5052.5,53.5,9.6),(5066,82,8.4),(5106,71,5.9)): rep(S,s,l); S.cyl(0,-.5,2.4,0,r,(176,176,170),'beton',32); S.cyl(0,1.4,2.4,0,r-.35,(150,150,146),'beton',32); [S.poly([((r-.3)*np.cos(a),1.7,(r-.3)*np.sin(a)),((r-.3)*np.cos(a+.197),1.7,(r-.3)*np.sin(a+.197)),(0,1.7,0)],(0,1,0),(58,112,100),'verre') for a in np.arange(0,6.28,.19635)]; S.box(-r,r,2.5,2.62,-.8,.8,(168,170,168),'metal'); [S.box(-r,r,y,y+.05,e,e+.04,(170,172,168),'metal') for y in(3.1,3.6) for e in(-.8,.76)]; S.seg=None
    charpente(S,5030,64,4,4,3,app=1,c=(96,104,104),a=.27); charpente(S,5108,58,3,3,6,c=(118,70,56)); charpente(S,5120,62,3,3,5,c=(96,100,96)); charpente(S,5133,52,2,3,3,c=(110,112,108)); charpente(S,5166,34,6,3,1,c=(120,124,120),app=1); charpente(S,5210,74,2,2,3,c=(96,104,98))
    rack(S,[(5106,38),(5122,74),(5150,130)]); rack(S,[(5060,97),(5122,74)]); rack(S,[(5168,64),(5182,100)]); rack(S,[(5180,84),(5210,68)]); rack(S,[(5042,58),(5058,95)],4.4)
    for s0,l0 in((5191,81),(5192,85.5),(5213,67.5),(5215,71.5)): rep(S,s0+9,l0-5,-.55); n=16; L=21; r=1.7; P=[(3.2+r*np.cos(2*np.pi*i/n),r*np.sin(2*np.pi*i/n)) for i in range(n+1)]; [S.poly([(-L/2,u,v),(L/2,u,v),(L/2,p,q),(-L/2,p,q)],(0,(u+p)/2-3.2,(v+q)/2),(226,226,222),'metal') for (u,v),(p,q) in zip(P[:-1],P[1:])]; [S.poly([(e*L/2,u,v),(e*(L/2+1),3.2,0),(e*L/2,p,q)],(e,0,0),(214,214,210),'metal') for (u,v),(p,q) in zip(P[:-1],P[1:]) for e in(-1,1)]; [S.box(x-.3,x+.3,-.3,2.2,-1.2,1.2,(160,158,152),'beton') for x in(-7,0,7)]; S.seg=None
    [cuve(S,s,l,r,h,c) for s,l,r,h,c in((5298,137,9.5,17.6,(214,214,208)),(5326,196,12.7,13.8,(206,206,200)),(5350,185,10.6,24.3,(198,202,204)),(5392,147,2.3,17.7,(200,190,160)),(5266,206,4.7,27,(214,204,176)),(5246,219,5,15.6,(206,208,204)),(4968,163,2.3,18.1,(204,180,120)),(5194,169,5.3,8.7,(214,214,210)))]
    for a_ in((5270,170,5,4,7,(112,74,62)),(5236,196,4,4,8,(104,108,104)),(5310,160,4,3,5,(118,84,70)),(5222,150,6,3,4,(96,104,100)),(5180,196,5,4,5,(110,112,108)),(5120,160,5,4,4,(112,80,68)),(5060,170,4,4,5,(100,106,104)),(5372,170,4,3,6,(110,76,62))): charpente(S,*a_[:5],c=a_[5])
    rack(S,[(5150,130),(5260,150),(5330,150)],7); rack(S,[(5182,100),(5226,185)],7)
    for s_,l_,r_,h_ in((5252,176,.9,52),(5342,212,1.3,46)): rep(S,s_,l_); S.cyl(0,-.5,h_,0,r_,(196,190,180),'beton',14); [S.cyl(0,h_-3-k*5,h_-1-k*5,0,r_+.02,(176,52,44),'beton',14) for k in range(3)]; S.seg=None
    # citernes-conteneurs rangées
    R=random.Random(3)
    for i in range(9):
        for j in range(3): rep(S,5246+i*4.4+j*2.2,53+j*5.2-i*.0,-.5); S.box(-3,3,.1,2.5,-1.15,1.15,(222,224,222) if R.random()<.85 else (96,150,96),'nervure'); S.seg=None
RAILS=[[(4672,40),(4720,34.6),(4790,28.5),(4850,24.6),(4900,22.6),(4960,22.0),(5010,22.2),(5040,23.5),(5070,25.4),(5120,26.8),(5160,27.4),(5240,27.6),(5262,29),(5290,33.5),(5320,42),(5336,48)],[(4800,31.6),(4850,28.6),(4900,26.6),(4960,25.7),(5005,24.6)],[(4895,20.0),(4950,18.6),(4985,18.2),(5010,18.6),(5040,20.6),(5070,22),(5130,23.2),(5200,24),(5236,24.2),(5256,26),(5280,30.4),(5305,36.8),(5325,43.4),(5345,51)]]
if __name__=='__main__':
    S=Bati(); M={}; E=[]
    def lot(s0,k0): [M.setdefault(int(np.clip(s0//100,33,66)),[]).append(j) for j in range(k0,len(S.P))]
    S.R=random.Random(1); E.append((technicentre(S,None),S.g,14.2)); lot(3450,0)
    for i,st,H in LISTE:
        o=BL[i]; k0=len(S.P); P,g,h=batir(S,o,st,H); E.append((P,g,h)); lot(float(np.mean(o['s'])),k0); print(i,sum(len(S.I[j]) for j in range(k0,len(S.P))),round(g,1),end=' | ',flush=True)
    for L in RAILS:   # voies découpées par 100 m
        q=sg.LineString(L)
        for a in range(4600,5400,100):
            p=q.intersection(sg.box(a,0,a+100,99)); 
            if p.geom_type=='LineString' and p.length>3: k0=len(S.P); voie(S,list(p.coords)); lot(a,k0)
    k0=len(S.P); T=RAILS[2]; q=sg.LineString(T); d=q.project(sg.Point(5243,24.6))
    for i in range(7): a,b=q.interpolate(d+i*15.4),q.interpolate(d+i*15.4+1); wagon(S,a.x,a.y,float(np.arctan2(b.y-a.y,b.x-a.x)),[(176,172,160),(222,222,218),(186,182,168),(226,226,222)][i%4])
    lot(5250,k0); k0=len(S.P); usine(S); lot(5150,k0); PY=[]
    for s,l,h in((4618,31,35),(4636,121,47),(3735,58,39.5)): k0=len(S.P); PY.append(pylone(S,s,l,h)); lot(s,k0)
    pickle.dump(E,open(D+'rue.pkl','wb')); tot=0
    import glob; [os.remove(f) for f in glob.glob(OUT+'i[0-9]*.bin')]
    for c,J in sorted(M.items()):
        v=np.concatenate([S.P[j] for j in J]);n=np.concatenate([S.N[j] for j in J]);col=np.concatenate([S.C[j] for j in J]); o=0; I=[]
        for j in J: b0=S.I[j].min(); I.append(S.I[j]-b0+o); o+=len(S.P[j])
        i=np.concatenate(I); lo=v.min(0);ex=(v.max(0)-lo).clip(1e-3);nv=len(v);p=np.zeros((nv,4),np.uint16);p[:,:3]=np.round((v-lo)/ex*65535); n3=n[:,:3]*ex; n3/=np.linalg.norm(n3,axis=1,keepdims=True)+1e-12; nn=np.zeros((nv,4),np.int8);nn[:,:3]=np.round(n3*127);nn[:,3]=np.round(np.clip(n[:,3],0,1)*127)
        open(OUT+f'i{c}.bin','wb').write(np.array([nv,i.size],np.uint32).tobytes()+np.r_[lo,ex].astype('<f4').tobytes()+p.tobytes()+nn.tobytes()+col.astype(np.uint8).tobytes()+i.astype(np.uint16 if nv<65536 else np.uint32).tobytes()); tot+=i.size//3; print('\n',c,nv,i.size//3,end='')
    print('\ntotal',tot)
