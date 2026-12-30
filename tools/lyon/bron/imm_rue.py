# immeubles posés sur leur emprise réelle (BD TOPO) : chaque côté de l'emprise reçoit sa façade
from imm import *
import json,shapely.geometry as sg
from quai_mesh import SPL,val
BT=None
def emprises():
    global BT
    if BT is None:
        from passe1 import sl
        BT=[]
        for q in json.load(open(D+'bati.json')):
            g=sg.shape(q['geometry'])
            for p in(g.geoms if hasattr(g,'geoms') else [g]):
                if p.geom_type!='Polygon': continue
                c=np.array(p.exterior.coords)[:-1,:2]; x,z=c[:,0]-841700,6516900-c[:,1]; s,l=sl(x,z); BT.append((np.c_[x,z],s,l,p.area,q['properties'].get('hauteur') or 9))
    return BT
def trouve(s0,l0,A=60):
    "emprise contenant (ou la plus proche de) ce point s,l"
    X,Z,tx,tz=frame(G,np.array([float(s0)])); p=sg.Point(X[0]-tz[0]*l0,Z[0]+tx[0]*l0); return min((b for b in emprises() if b[3]>A),key=lambda b:sg.Polygon(b[0]).distance(p))
def seg(S,p,q):
    d=q-p; L=float(np.hypot(*d)); u=d/L; S.seg=(p,u,np.array([u[1],-u[0]])); return L
def baies(L,pas,marge=1.1):
    n=max(0,int((L-2*marge+pas*.35)//pas)); return [L/2+(i-(n-1)/2)*pas for i in range(n)]
def facade(S,L,H,st):
    "étages réguliers : st = dict(mur, trim, rdc, et, pas, w, h, opt, socle, balcon(col), bande)"
    R=S.R; hs=st.get('hs',3.6); he=st.get('et',3.0); C=baies(L,st.get('pas',2.7)); n=max(0,int((H-hs-.5+.3)//he)); w,h=st.get('w',1.15),st.get('h',1.6); ap=st.get('allege',.95); T=[]; B=[]
    for j in range(n):
        for c in C: u=hs+j*he+ap; T.append((c-w/2,c+w/2,u,u+h)); B.append((c,w,u,u+h,j))
    rd=[]
    if st.get('rdc') and L>5:
        for c in baies(L,st.get('pasr',3.2)): rd.append((c-1.05,c+1.05,st.get('r0',.1),hs-.55))
    so,m=st.get('socle',sh(st['mur'],.86)),st['mur']; fm,fs=st.get('fm','enduit'),st.get('fs','pierre')
    S.mur(0,L,-1.2,H,T+rd,lambda y:so if y<hs-.05 else m,lambda y:fs if y<hs-.05 else fm)
    for i,(c,w_,u,v,j) in enumerate(B):
        o=dict(mur=m,trim=st.get('trim',(232,228,218)),fmur=fm,lamb=0,men=st.get('men',(236,234,228)),**st.get('opt',{})); 
        if st.get('all'): S.box(c-w_/2-.05,c+w_/2+.05,u-ap+.05,u-.1,0,.03,st['all'],'peint')
        S.baie(c,w_,u,v,o)
    for r in rd: S.ouv(*r,R.choice(st['rdc']),so)
    if st.get('bande'): S.bandeau(0,L,hs-.05,st.get('trim',(232,228,218)))
    k=st.get('balcon')
    if k and L>7:
        for j in range(n):
            for i in range(0,len(C)-1,k): a,b=C[i]-w/2-.4,C[i+1]+w/2+.4; S.balcon(max(.1,a),min(L-.1,b),hs+j*he+.05,1.15,st.get('dalle',(206,202,194)),deco=0,cons=0,fer=st.get('fer',(120,122,122)))
def aveugle(S,L,H,st): S.mur(0,L,-1.2,H,[],lambda y:st.get('socle',sh(st['mur'],.86)) if y<st.get('hs',3.6)-.05 else st['mur'],lambda y:st.get('fs','pierre') if y<st.get('hs',3.6)-.05 else st.get('fm','enduit'))
def toits(S,P,H,st):
    "toit : plat avec acrotère, ou à pans sur l'emprise rétrécie"
    t=st.get('toit','plat'); poly=sg.Polygon(P)
    def nappe(Q,y,c,f):
        import mapbox_earcut as ec
        Q=np.asarray(Q); I=ec.triangulate_float64(Q,np.array([len(Q)],np.uint32)).reshape(-1,3); V=np.c_[Q[:,0],np.full(len(Q),S.g+y),Q[:,1]]; d=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]])[:,1]; I=np.where((d<0)[:,None],I[:,::-1],I); S.P.append(V);S.N.append(np.tile([0,1,0,0],(len(V),1)));S.C.append(np.tile([*c,F[f]*16+8],(len(V),1)));S.I.append(I+S.k);S.k+=len(V)
    if t=='plat': nappe(P,H-.35,(128,124,118),'beton'); return
    dep,ht,f,c=dict(tuile=(3.6,1.9,'tuile',(172,112,84)),ardoise=(1.3,3.4,'tuile',(82,86,94)),zinc=(2.4,1.5,'nervure',(140,146,150)))[t]
    q=poly.buffer(-dep,join_style=2)
    if q.is_empty or q.geom_type!='Polygon': dep*=.5; ht*=.5; q=poly.buffer(-dep,join_style=2)
    if q.is_empty: nappe(P,H,c,f); return
    q=max(q.geoms,key=lambda g:g.area) if hasattr(q,'geoms') else q; Q=np.array(q.exterior.coords)[:-1]; nappe(Q,H+ht,c if t!='ardoise' else (120,122,126),f if t!='ardoise' else 'beton')
    # pans : chaque côté relié au sommet intérieur le plus proche
    for a,b in zip(P,np.roll(P,-1,0)):
        i,j=[int(np.argmin(((Q-x)**2).sum(1))) for x in(a,b)]; V=[np.array([a[0],S.g+H,a[1]]),np.array([b[0],S.g+H,b[1]]),np.array([Q[j][0],S.g+H+ht,Q[j][1]])]+([] if i==j else [np.array([Q[i][0],S.g+H+ht,Q[i][1]])]); V=np.array(V); n=np.cross(V[1]-V[0],V[2]-V[0]); n/=np.linalg.norm(n)+1e-9; up=n[1]>0; n=n if up else -n; T=[(0,k,k+1) if up else (0,k+1,k) for k in range(1,len(V)-1)]
        S.P.append(V);S.N.append(np.tile([*n,0],(len(V),1)));S.C.append(np.tile([*c,F[f]*16+8],(len(V),1)));S.I.append(np.array(T)+S.k);S.k+=len(V)
def batir(S,s0,l0,st,H=None,A=60,vus=(-1.01,1.01),g=None):
    "vus : façades percées si leur normale regarde la route ; les autres restent aveugles"
    P,s,l,ar,h=trouve(s0,l0,A); P=np.array(sg.Polygon(P).simplify(.25).exterior.coords)[:-1]; pg=sg.Polygon(P)
    if pg.exterior.is_ccw: P=P[::-1]
    H=H or h; S.R=random.Random(int(s0*7+l0)); y=val(SPL,P[:,0],P[:,1]); S.g=float(np.nanpercentile(y,15)) if g is None else g; X,Z,tx,tz=[v[0] for v in frame(G,np.array([float(s0)]))]; droite=np.array([-tz,tx]); fait=0
    for a,b in zip(P,np.roll(P,-1,0)):
        if np.hypot(*(b-a))<.4: continue
        L=seg(S,a,b); m=(a+b)/2+S.seg[2]*.5
        if pg.contains(sg.Point(*m)): S.seg=(S.seg[0],S.seg[1],-S.seg[2])
        v=-float(S.seg[2]@droite); lon=float(S.seg[2]@np.array([tx,tz]))
        if L>3.2 and v>-.35: (st.get('fac') or facade)(S,L,H,st)
        else: aveugle(S,L,H,st)
        if st.get('toit') in('tuile','ardoise','zinc'): S.box(-.2,L+.2,H-.35,H,0,.45,st.get('corn',(214,206,192)),'pierre',cot=0)
        else: S.box(0,L,H-.05,H+.12,-.35,.08,sh(st['mur'],.9),'beton',cot=0)
    S.seg=None; toits(S,P,H,st); return P,S.g,H
# ---------- façades particulières ----------
def aquarium(S,L,H,st):
    c=(150,156,162); S.mur(0,L,-1.2,4.0,[],(196,200,202),'beton'); S.box(0,L,3.95,4.1,0,.06,(120,126,132),'metal',cot=0); a=2.7; R=S.R
    # pointes de diamant : carreaux posés sur l'angle, coupés aux rives
    clip=lambda Q:list(sg.Polygon([(p[0],p[1]) for p in Q]).intersection(sg.box(0,4.1,L,H)).exterior.coords)[:-1] if sg.Polygon([(p[0],p[1]) for p in Q]).intersection(sg.box(0,4.1,L,H)).geom_type=='Polygon' and not sg.Polygon([(p[0],p[1]) for p in Q]).intersection(sg.box(0,4.1,L,H)).is_empty else []
    S.q(0,L,4.1,H,-.02,sh(c,.8),'peint')
    for j in range(-1,int((H-4)/a*2)+3):
        for i in range(-1,int(L/a)+2):
            x=i*a+(j%2)*a/2; y=4.1+j*a/2; e=R.choice([.0,.18,.32,.42]); q=[(x-a/2,y),(x,y-a/2),(x+a/2,y),(x,y+a/2)]
            for k in range(4):
                p0,p1=q[k],q[(k+1)%4]; tri=clip([p0,p1,(x,y)])
                if len(tri)<3: continue
                # hauteur du relief : linéaire du bord (0) au centre (e)
                M=np.array([[*p0,1],[*p1,1],[x,y,1]]); co=np.linalg.solve(M,[0,0,e]); S.poly([(u,v,float(co@[u,v,1])+.01) for u,v in tri],(0,0,1),sh(c,[.92,.86,1.06,1.12][k]),'peint')
    for x in np.arange(2.5,L-2,7.): S.box(x,x+1.1,1.6,2.5,0,.05,(120,124,126),'persienne')
def mairie(S,L,H,st):
    m,t=(226,214,190),(236,228,210); H2=H; C=baies(L,3.1,1.2); T=[(c-.65,c+.65,1.9,4.7) for c in C]+[(c-.65,c+.65,6.3,9.1) for c in C]
    D=None
    if L>16: D=C[len(C)//2]; T=[q for q in T if not(q[2]<3 and abs((q[0]+q[1])/2-D)<.1)]+[(D-.9,D+.9,1.0,4.7)]
    S.mur(0,L,-1.2,H2,T,lambda y:(196,184,162) if y<1.2 else m,lambda y:'appareil')
    for q in T:
        c=(q[0]+q[1])/2
        if D is not None and abs(c-D)<.1 and q[2]<3: S.ouv(*q,'p',m,arc=.8,c=(74,66,54)); continue
        S.baie(c,q[1]-q[0],q[2],q[3],dict(mur=m,trim=t,fmur='pierre',enc=.2,etat='o',lamb=0,men=(224,222,214),fronton='plat' if q[2]>5 else 0,e=.3))
    S.bandeau(0,L,5.4,t,.3,.16); S.corniche(0,L,H2-.9,H2,.6,t,dent=1); S.bandeau(0,L,1.2,t,.2,.1)
    if D is not None:   # avant-corps : balcon, perron, fronton à horloge
        S.balcon(D-2.2,D+2.2,5.75,1.1,t,deco=1); [S.box(D-1.6-.3*i,D+1.6+.3*i,.0-.2+(3-i)*.25-.25,.0+(3-i)*.25,0,1.2+.35*i,(190,182,166)) for i in range(4)]
        S.box(D-2.6,D+2.6,H2,H2+2.6,-1.2,.35,m,'appareil'); S.corniche(D-2.8,D+2.8,H2+2.6,H2+3.1,.5,t); n=16; S.poly([(D+.75*np.cos(2*np.pi*i/n),H2+1.4+.75*np.sin(2*np.pi*i/n),.38) for i in range(n)],(0,0,1),(238,236,228),'peint'); [S.poly([(D-.03,H2+1.4,.4),(D+.03,H2+1.4,.4),(D+a,H2+1.4+b,.4)],(0,0,1),(30,30,32),'peint') for a,b in((.0,.55),(.36,.12))]
        S.box(D-1.0,D+1.0,H2+3.1,H2+5.0,-2.4,-.6,(150,146,138),'appareil'); S.box(D-1.2,D+1.2,H2+5.0,H2+5.25,-2.6,-.4,t); S.poly([(D-1.1,H2+5.25,-.5),(D+1.1,H2+5.25,-.5),(D,H2+7.4,-1.5)],(0,.5,1),(82,86,94),'tuile')
GR=dict(mur=(186,180,170),trim=(232,230,224),opt=dict(enc=.12,vol=(226,224,216),ram=0),pas=2.9,et=2.95,hs=3.2,w=1.3,h=1.55,balcon=3,fer=(196,196,192),socle=(190,176,152),fs='moellon',dalle=(196,190,180))
BLEU=dict(mur=(214,206,190),trim=(236,236,232),opt=dict(enc=0,vol=(222,222,216)),pas=2.05,et=2.95,hs=3.2,w=1.75,h=1.45,all=(120,156,184),socle=(206,198,184),fs='beton',fm='beton')
BLANC_=dict(mur=(232,228,218),trim=(214,206,192),opt=dict(enc=.12,vol=(200,204,206),ram=.45),pas=2.5,et=3.1,hs=4.0,w=1.1,h=1.9,allege=.7,rdc=['v','r','p','v'],toit='tuile',bande=1)
CREME=dict(mur=(228,206,166),trim=(236,226,204),opt=dict(enc=.14,vol=(150,146,138),etat=None,ram=.4),pas=2.55,et=3.35,hs=4.3,w=1.12,h=1.95,allege=.7,rdc=['v','v','r','p'],toit='tuile',bande=1)
ROSE=dict(CREME,mur=(222,172,142)); BETON=dict(GR,mur=(206,200,190),fs='beton',socle=(178,172,162),balcon=2)
LISTE=[  # abscisse, latéral, style, hauteur
 (2492,42,CREME,17.6),(2705,40,dict(fac=aquarium,mur=(176,182,188),fm='nervure',socle=(196,200,202),fs='beton',hs=4),16.4),
 (2828,40,dict(fac=mairie,mur=(226,214,190),toit='ardoise',hs=1.2,socle=(196,184,162)),10.4),
 (2992,42,BLEU,18.6),(3050,40,GR,20.6),(3120,60,BETON,17.4),(2806,75,BLANC_,8.4),(2861,68,BLANC_,16.4),(2876,67,ROSE,15.6),(2891,67,CREME,15.4),(2859,82,BLANC_,16.4),(2913,79,BETON,16.6),(2969,81,BETON,14.4),(3008,83,CREME,7.4),(3200,100,dict(BLEU,all=None,mur=(196,196,190)),7.2)]
# murs de soutènement en pierre : le long d'une ligne (s, latéral), du trottoir jusqu'au terrain d'en haut
MURS=[[(2403,21.2),(2414,25.3),(2424,33.1),(2432,35.4),(2441,37.0),(2450,34.6),(2462,33.4),(2476,33.2)],[(2509,34.4),(2517,37.0),(2560,37.0),(2586,33.2)]]
def soutien(S,L):
    from quai_mesh import alt; O=[]; pi,ca=(176,162,138),(206,196,176)
    def w(s,l): X,Z,tx,tz=frame(G,np.array([float(s)])); return np.array([X[0]-tz[0]*l,Z[0]+tx[0]*l])
    q=sg.LineString(L); n=int(q.length/2.6); T=[q.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]; W=[w(*p) for p in T]; B=[float(alt(p[0],min(p[1],37)))-.3 for p in T]; H=[]
    for i,p in enumerate(T):
        a,b=np.array(T[max(0,i-1)]),np.array(T[min(n,i+1)]); d=b-a; no=np.array([-d[1],d[0]])/np.hypot(*d); no=no if no[1]>0 else -no; z=[float(val(SPL,*[np.array([v]) for v in w(*(np.array(p)+no*k))])[0]) for k in(2.2,3.2)]; H.append(np.clip(max(z)+.25,B[i]+1.1,B[i]+5.5))
    H=nd.gaussian_filter1d(np.array(H),1.5,mode='nearest'); cen=w(2480,16)
    for i in range(n):
        a,b=W[i],W[i+1]; L_=seg(S,a,b); 
        if (cen-a)@S.seg[2]<0: S.seg=(S.seg[0],S.seg[1],-S.seg[2])
        S.g=0.; h0,h1=H[i],H[i+1]; S.poly([(0,B[i],0),(L_,B[i+1],0),(L_,h1,0),(0,h0,0)],(0,0,1),pi,'moellon'); S.poly([(0,h0,.12),(L_,h1,.12),(L_,h1+.22,.12),(0,h0+.22,.12)],(0,0,1),ca,'pierre'); S.poly([(0,h0+.22,.12),(L_,h1+.22,.12),(L_,h1+.22,-.7),(0,h0+.22,-.7)],(0,1,0),ca,'pierre'); S.poly([(0,h0,.12),(L_,h1,.12),(L_,h1,0),(0,h0,0)],(0,-1,0),sh(ca,.6),'pierre'); S.poly([(0,h0+.22,-.7),(L_,h1+.22,-.7),(L_,B[i+1],-.7),(0,B[i],-.7)],(0,0,-1),pi,'moellon')
        for k in range(int(L_/.5)+1): x=min(L_-.02,k*.5); y=h0+(h1-h0)*x/L_+.22; S.poly([(x,y,-.2),(x+.03,y,-.2),(x+.03,y+1.0,-.2),(x,y+1.0,-.2)],(0,0,1),(92,96,96),'metal')
        for e in(.5,1.0): S.poly([(0,h0+.2+e,-.2),(L_,h1+.2+e,-.2),(L_,h1+.24+e,-.2),(0,h0+.24+e,-.2)],(0,0,1),(92,96,96),'metal')
        O.append((a,b,float(min(B[i],B[i+1])),float(max(h0,h1))))
    S.seg=None; return O
def tout(S,M):
    E=[]
    for s0,l0,st,H in LISTE:
        k0=len(S.P); P,g,h=batir(S,s0,l0,st,H); E.append((P,g,h)); [M.setdefault(int(s0//100),[]).append(j) for j in range(k0,len(S.P))]; print(s0,sum(len(S.I[j]) for j in range(k0,len(S.P))),round(g,1),end=' | ',flush=True)
    mu=[]
    for L in MURS: k0=len(S.P); mu+=soutien(S,L); M.setdefault(int(L[0][0]//100),[]).extend(range(k0,len(S.P)))
    import pickle; pickle.dump(mu,open(D+'murs.pkl','wb')); pickle.dump(E,open(D+'rue.pkl','wb'))
