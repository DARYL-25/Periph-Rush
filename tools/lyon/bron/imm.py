# immeubles du quai en vraie géométrie : baies en creux, menuiseries, lambrequins, volets, garde-corps, corniches, vitrines
# cotes relevées sur les façades redressées (Panoramax, Licence Ouverte) ; repère local : s (long de la route), h (hauteur), d (saillie vers la route)
from passe1 import *
from sols import SPL,val
PAN=[]
from passe2 import OUT
import random
F=dict(enduit=0,pierre=1,moellon=2,verre=3,peint=4,metal=5,beton=6,rideau=7,persienne=8,tuile=9,bois=10,nervure=11,serigraphie=12,vitrine=13,appareil=14,sombre=15)
def sh(c,k): return tuple(max(0,min(255,x*k)) for x in c)
class Bati:
    def __init__(S): S.P=[];S.N=[];S.C=[];S.I=[];S.k=0;S.seed=0
    def debut(S,s0,s1,lat=None,g=None):
        S.g=float(np.median(ysol(np.linspace(s0,s1,40)))) if g is None else g; S.lat=lat or (lambda s:latp(np.atleast_1d(s))); S.R=random.Random(int(s0*10))
    seg=None   # façade sur un segment quelconque : (origine, direction, normale) dans le plan
    cote=None   # flanc : (abscisse, latéral de départ, sens) ; la coordonnée locale « s » s'enfonce alors dans l'îlot
    def w(S,a):
        a=np.asarray(a,float)
        if S.seg: o,u,n=S.seg; p=o[None]+a[:,:1]*u[None]+a[:,2:]*n[None]; return np.c_[p[:,0],S.g+a[:,1],p[:,1]]
        if S.cote: se,l0,sg=S.cote; X,Z,tx,tz=frame(G,se+sg*a[:,2]); l=l0+a[:,0]; return np.c_[X-tz*l,S.g+a[:,1],Z+tx*l]
        s=a[:,0]; X,Z,tx,tz=frame(G,s); l=S.lat(s)-a[:,2]; return np.c_[X-tz*l,S.g+a[:,1],Z+tx*l]
    def poly(S,pts,n,c,f,seed=0):
        "polygone convexe ; n = normale locale (s,h,d)"
        p=S.w(pts)
        if S.seg: tx,tz=S.seg[1]; sg_=S.seg[2]
        else: s=np.mean([q[0] for q in pts]) if not S.cote else S.cote[0]; _,_,tx,tz=frame(G,np.array([s])); tx,tz=tx[0],tz[0]
        if S.cote: n=(n[2]*S.cote[2],n[1],-n[0])
        N=np.array([n[0]*tx+n[2]*tz,n[1],n[0]*tz-n[2]*tx]) if not S.seg else np.array([n[0]*tx+n[2]*sg_[0],n[1],n[0]*tz+n[2]*sg_[1]]); N/=np.linalg.norm(N)+1e-9
        # façade biaise ou arrondie : normale recalculée pour les faces frontales
        cr=np.zeros(3)
        for i in range(1,len(p)-1): cr=cr+np.cross(p[i]-p[0],p[i+1]-p[0])
        L=np.linalg.norm(cr)
        if L<1e-8: return
        cr/=L; av=np.dot(cr,N)>0; Nn=cr if av else -cr
        T=[(0,i,i+1) if av else (0,i+1,i) for i in range(1,len(p)-1)]
        S.P.append(p);S.N.append(np.tile([*Nn,seed],(len(p),1))); c=np.array(c,float)
        S.C.append(np.c_[np.clip(np.tile(c,(len(p),1)) if c.ndim==1 else c,0,255),np.full(len(p),F[f]*16+8)]); S.I.append(np.array(T)+S.k); S.k+=len(p)
    def q(S,s0,s1,h0,h1,d,c,f,seed=0): S.poly([(s0,h0,d),(s1,h0,d),(s1,h1,d),(s0,h1,d)],(0,0,1),c,f,seed)
    def box(S,s0,s1,h0,h1,d0,d1,c,f='pierre',dos=0,bas=1,haut=1,cot=1):
        "pavé, d0 au mur, d1 en saillie"
        S.q(s0,s1,h0,h1,d1,c,f)
        if haut: S.poly([(s0,h1,d0),(s1,h1,d0),(s1,h1,d1),(s0,h1,d1)],(0,1,0),c,f)
        if bas: S.poly([(s0,h0,d0),(s1,h0,d0),(s1,h0,d1),(s0,h0,d1)],(0,-1,0),sh(c,.72),f)
        if cot:
            for s,n in((s0,-1),(s1,1)): S.poly([(s,h0,d0),(s,h0,d1),(s,h1,d1),(s,h1,d0)],(n,0,0),sh(c,.92),f)
    def cyl(S,s,h0,h1,d,r,c,f='beton',n=10):
        for i in range(n):
            a,b=[2*np.pi*(i+k)/n for k in(0,1)]; m=(a+b)/2; S.poly([(s+r*np.cos(a),h0,d+r*np.sin(a)),(s+r*np.cos(b),h0,d+r*np.sin(b)),(s+r*np.cos(b),h1,d+r*np.sin(b)),(s+r*np.cos(a),h1,d+r*np.sin(a))],(np.cos(m),0,np.sin(m)),c,f)
    def mur(S,s0,s1,h0,h1,trous,c,f,d=0,ex=()):
        "mur percé : grille complète, sans jonction en T"
        xs=sorted({round(v,3) for v in [s0,s1,*ex,*([] if S.cote or S.seg else [p[0] for p in PAN if s0<p[0]<s1]),*[t[0] for t in trous],*[t[1] for t in trous]] if s0-1e-6<=v<=s1+1e-6}); ys=sorted({round(v,3) for v in [h0,h1,*[t[2] for t in trous],*[t[3] for t in trous]] if h0-1e-6<=v<=h1+1e-6})
        for a,b in zip(xs[:-1],xs[1:]):
            for u,v in zip(ys[:-1],ys[1:]):
                m,n=(a+b)/2,(u+v)/2
                if b-a<.004 or any(t[0]<m<t[1] and t[2]<n<t[3] for t in trous): continue
                col=c(n) if callable(c) else c; ff=f(n) if callable(f) else f; S.q(a,b,u,v,d,col,ff)
    def tableau(S,s0,s1,h0,h1,e,c,f='enduit',d=0):
        S.poly([(s0,h0,d),(s0,h0,d-e),(s0,h1,d-e),(s0,h1,d)],(1,0,0),sh(c,.86),f); S.poly([(s1,h0,d),(s1,h0,d-e),(s1,h1,d-e),(s1,h1,d)],(-1,0,0),sh(c,.86),f)
        S.poly([(s0,h1,d),(s1,h1,d),(s1,h1,d-e),(s0,h1,d-e)],(0,-1,0),sh(c,.6),f); S.poly([(s0,h0,d),(s1,h0,d),(s1,h0,d-e),(s0,h0,d-e)],(0,1,0),sh(c,.95),'pierre')
    def vitre(S,s0,s1,h0,h1,d,f='verre',c=(38,46,52)): S.seed=(S.seed*37+53)%127; S.q(s0,s1,h0,h1,d,c,f,S.seed/127)
    def croisee(S,s0,s1,h0,h1,d,c=(236,233,224),bat=2,trav=(.72,),f='peint',b=.065):
        "fenêtre à battants"
        S.vitre(s0,s1,h0,h1,d-.05); 
        for a,bb,u,v in[(s0,s0+b,h0,h1),(s1-b,s1,h0,h1),(s0+b,s1-b,h1-b,h1),(s0+b,s1-b,h0,h0+b*1.5)]: S.q(a,bb,u,v,d,c,f)
        for i in range(1,bat): x=s0+(s1-s0)*i/bat; S.box(x-b*.75,x+b*.75,h0,h1,d-.05,d+.02,c,f,bas=0,haut=0)
        for t in trav: y=h0+(h1-h0)*t; S.q(s0+b,s1-b,y-b*.35,y+b*.35,d-.01,c,f)
    def lambrequin(S,s0,s1,h1,d,c=(196,196,190),h=.26):
        n=max(4,int((s1-s0)/.13)); S.q(s0,s1,h1-h,h1,d,c,'peint')
        for i in range(n): a=s0+(s1-s0)*i/n;b=s0+(s1-s0)*(i+1)/n; S.poly([(a,h1-h,d),(b,h1-h,d),((a+b)/2,h1-h-.075,d)],(0,0,1),c,'peint')
    def rampe(S,s0,s1,h0,h1,d,c=(34,35,38),pas=.115,deco=0,cot=0,f='metal'):
        "garde-corps en fer"
        e=.022
        def pan(P,Q):   # P,Q : (s,d)
            L=np.hypot(Q[0]-P[0],Q[1]-P[1]); n=max(1,int(L/pas)); u=((Q[0]-P[0])/L,(Q[1]-P[1])/L); no=(-u[1],0,u[0]) if u[0]>=0 else (u[1],0,-u[0])
            pt=lambda t,h:(P[0]+u[0]*t,h,P[1]+u[1]*t)
            if abs(u[0])<.1: no=(np.sign(P[0]-(s0+s1)/2),0,0)
            def lat_(t0,t1,a,b): S.poly([pt(t0,a),pt(t1,a),pt(t1,b),pt(t0,b)],no,c,f)
            lat_(0,L,h1-.045,h1); lat_(0,L,h0+.05,h0+.08)
            if deco: lat_(0,L,h1-.2,h1-.175)
            for i in range(n+1): t=L*i/n; lat_(max(0,t-e/2),min(L,t+e/2),h0,h1-.045)
            if deco:
                m=max(1,int(L/.46))
                for i in range(m):   # croix et volutes
                    a=L*(i+.12)/m;b=L*(i+.88)/m;y0,y1=h0+.1,h1-.22
                    for (x0,yy0,x1,yy1) in((a,y0,b,y1),(a,y1,b,y0)): S.poly([pt(x0-.014,yy0),pt(x0+.014,yy0),pt(x1+.014,yy1),pt(x1-.014,yy1)],no,c,f)
        pan((s0,d),(s1,d))
        if cot: 
            for s in(s0,s1): pan((s,.02),(s,d))
    def balcon(S,s0,s1,h,d,c,deco=1,rh=1.0,cons=1,fer=(34,35,38)):
        S.box(s0,s1,h-.16,h,0,d,c); S.box(s0+.05,s1-.05,h-.24,h-.16,0,d-.07,sh(c,.92),haut=0)
        if cons:
            n=max(2,int((s1-s0)/1.5)+1)
            for i in range(n):
                x=s0+.3+(s1-s0-.6)*i/(n-1); S.poly([(x-.09,h-.24,0),(x-.09,h-.24,d*.8),(x-.09,h-.42,d*.7),(x-.09,h-.85,0)],(-1,0,0),c,'pierre'); S.poly([(x+.09,h-.24,0),(x+.09,h-.24,d*.8),(x+.09,h-.42,d*.7),(x+.09,h-.85,0)],(1,0,0),c,'pierre')
                S.poly([(x-.09,h-.42,d*.7),(x+.09,h-.42,d*.7),(x+.09,h-.24,d*.8),(x-.09,h-.24,d*.8)],(0,0,1),c,'pierre'); S.poly([(x-.09,h-.85,0),(x+.09,h-.85,0),(x+.09,h-.42,d*.7),(x-.09,h-.42,d*.7)],(0,-.6,1),sh(c,.8),'pierre')
        S.rampe(s0+.04,s1-.04,h,h+rh,d-.05,fer,deco=deco,cot=1)
    def bandeau(S,s0,s1,h,c,e=.16,d=.09): S.box(s0,s1,h-e/2,h+e/2,0,d,c,cot=1); S.box(s0,s1,h-e/2-.06,h-e/2,0,d*.5,sh(c,.94),haut=0,cot=0)
    def corniche(S,s0,s1,h0,h1,d,c,dent=0,arr=.6):
        n=3
        for i in range(n): S.box(s0,s1,h0+(h1-h0)*i/n,h0+(h1-h0)*(i+1)/n,-arr if i==n-1 else 0,d*(i+1)/n,sh(c,.94+.03*i))
        if dent:
            for x in np.arange(s0+.2,s1-.2,.42): S.box(x,x+.2,h0-.18,h0+.02,0,d*.45,c,haut=0)
    def egout(S,s0,s1,h0,h1,d,bois=(92,78,66),zinc=(120,124,126)):
        "avant-toit lyonnais : chevrons apparents, planches, gouttière, tuiles"
        S.poly([(s0,h0+.28,0),(s1,h0+.28,0),(s1,h0+.05,d),(s0,h0+.05,d)],(0,-1,.2),sh(bois,.62),'bois')
        for x in np.arange(s0+.2,s1-.1,.48): S.poly([(x,h0+.14,0),(x+.09,h0+.14,0),(x+.09,h0-.04,d*.93),(x,h0-.04,d*.93)],(0,-1,.2),bois,'bois'); S.q(x,x+.09,h0-.04,h0+.07,d*.93,bois,'bois'); S.poly([(x,h0+.14,0),(x,h0+.28,0),(x,h0+.07,d*.93),(x,h0-.04,d*.93)],(-1,0,0),sh(bois,.8),'bois')
        S.box(s0,s1,h0+.03,h0+.17,d-.02,d+.13,zinc,'metal',cot=1); S.poly([(s0,h0+.16,d),(s1,h0+.16,d),(s1,h1+.5,-2.4),(s0,h1+.5,-2.4)],(0,1,.4),(166,104,76),'tuile')
        for s,n in((s0,-1),(s1,1)): S.poly([(s,h0+.05,d),(s,h0+.16,d),(s,h1+.5,-2.4),(s,h0+.28,-2.4)],(n,0,0),bois,'bois')
    def descente(S,s,h0,h1,c=(128,132,134)): S.box(s-.055,s+.055,h0,h1,.03,.15,c,'metal',haut=0,bas=0); [S.box(s-.075,s+.075,y,y+.05,0,.17,sh(c,.8),'metal') for y in np.arange(h0+1,h1,2.6)]
    def baie(S,c,w,h0,h1,o):
        "fenêtre d'immeuble ancien complète"
        s0,s1=c-w/2,c+w/2; e=o.get('e',.24); mur=o['mur']; tr=o['trim']; ft=o.get('fmur','enduit'); S.tableau(s0,s1,h0,h1,e,tr if o.get('enc') else mur,ft)
        k=o.get('enc',0)
        if k:
            for a,b,u,v in((s0-k,s0,h0-.02,h1+k),(s1,s1+k,h0-.02,h1+k),(s0,s1,h1,h1+k)): S.box(a,b,u,v,0,.05,tr,'pierre',bas=0,haut=(v>h1))
        S.box(s0-k-.05,s1+k+.05,h0-.13,h0-.01,0,.13,tr,'pierre')
        fr=o.get('fronton',0)
        if fr: 
            y=h1+k+.1; S.box(s0-k-.1,s1+k+.1,y,y+.12,0,.18,tr)
            if fr=='arc':
                R=(s1-s0)/2+k+.1; n=7; pt=[(c+R*np.cos(np.pi*i/n),y+.12+.36*np.sin(np.pi*i/n)) for i in range(n+1)]
                for (a,u),(b,v) in zip(pt[:-1],pt[1:]): S.poly([(a,u,0),(b,v,0),(b,v,.2),(a,u,.2)],(0,1,0),tr,'pierre'); S.poly([(a,u,.2),(b,v,.2),(c+(b-c)*.86,y+.12+(v-y-.12)*.72,.2),(c+(a-c)*.86,y+.12+(u-y-.12)*.72,.2)],(0,0,1),tr,'pierre'); S.poly([(c+(a-c)*.86,y+.12+(u-y-.12)*.72,.05),(c+(b-c)*.86,y+.12+(v-y-.12)*.72,.05),(c,y+.12,.05)],(0,0,1),sh(tr,.9),'pierre')
            if fr=='tri':
                R=(s1-s0)/2+k+.12; 
                for g in(-1,1): S.poly([(c+g*R,y+.12,.2),(c,y+.55,.2),(c,y+.42,.2),(c+g*(R-.2),y+.12,.2)],(0,0,1),tr,'pierre'); S.poly([(c+g*R,y+.12,0),(c+g*R,y+.12,.2),(c,y+.55,.2),(c,y+.55,0)],(g*.4,1,0),tr,'pierre')
                S.poly([(c-R+.1,y+.12,.05),(c+R-.1,y+.12,.05),(c,y+.5,.05)],(0,0,1),sh(tr,.88),'pierre')
        r=S.R.random(); et=o.get('etat'); 
        if et is None: et='o' if r<.52 else 'f' if r<.70 else 'm'
        lh=o.get('lamb',.26); top=h1
        if lh: S.lambrequin(s0,s1,h1,-.07,o.get('clamb',(188,188,182)),lh)
        if et!='f': S.croisee(s0,s1,h0,h1,-e+.02,o.get('men',(236,233,224)))
        vol=o.get('vol',(150,148,142)); 
        if et=='f': S.q(s0,s1,h0,h1,-e+.09,vol,'rideau')
        if et=='m': S.q(s0,s1,h1-(h1-h0)*S.R.uniform(.25,.62),h1,-e+.10,vol,'rideau')
        if et=='p':   # persiennes repliées contre le tableau ou closes
            if r<.35: [S.q(s0+(s1-s0)*i/4+.01,s0+(s1-s0)*(i+1)/4-.01,h0,h1,-e+.12,vol,'persienne') for i in range(4)]
            else:
                for a,g in((s0,1),(s1,-1)): S.poly([(a,h0,-.01),(a+g*.3,h0,-.11),(a+g*.3,h1,-.11),(a,h1,-.01)],(g*.3,0,1),vol,'persienne')
        if o.get('ram'): S.rampe(s0-.02,s1+.02,h0-.01,h0+o['ram'],.07,deco=o.get('deco',0),cot=1)
        if o.get('ram') and S.R.random()<.16:   # jardinière
            x=c-w*.35; S.box(x,x+w*.7,h0+.02,h0+.2,.08,.24,(120,70,48),'peint')
            for i in range(9): a=x+w*.7*(i+.5)/9; z=S.R.uniform(.22,.42); col=S.R.choice([(58,92,40),(70,104,46),(176,40,48),(196,84,110)]); S.poly([(a-.08,h0+.18,.17),(a+.08,h0+.18,.17),(a+.05,h0+z,.2+S.R.uniform(-.05,.05)),(a-.06,h0+z-.03,.14)],(0,.3,1),col,'peint')
    def ouv(S,s0,s1,h0,h1,t,mur,e=.3,c=None,arc=0,fm='pierre'):
        "ouverture de rez-de-chaussée ; t : v vitrine, p porte bois, m métal, g grille, r rideau, a anthracite, n noir"
        S.tableau(s0,s1,h0,h1,e,mur,fm); m=(s0+s1)/2; w=s1-s0
        if arc:   # écoinçons
            R=w/2; y0=h1-arc; n=8
            for g in(-1,1):
                P=[(m+g*R*np.cos(np.pi/2*i/n),y0+arc*np.sin(np.pi/2*i/n)) for i in range(n+1)]
                for (a,u),(b,v) in zip(P[:-1],P[1:]): S.poly([(a,u,0),(b,v,0),(b,h1,0),(a,h1,0)],(0,0,1),mur,fm); S.poly([(a,u,0),(b,v,0),(b,v,-e),(a,u,-e)],(-g,-1,0),sh(mur,.7),fm)
        cm=c or (62,64,66)
        if t=='v':
            S.vitre(s0,s1,h0,h1,-e-.02,'vitrine',(34,38,40)); n=max(1,round(w/1.25)); b=.055
            S.box(s0,s1,h0,h0+.32,-e-.02,-e+.05,cm,'peint',bas=0); y=h0+(h1-h0)*.74; S.q(s0,s1,y-.04,y+.04,-e+.03,cm,'peint')
            for i in range(n+1): x=s0+(s1-s0)*i/n; S.box(max(s0,x-b),min(s1,x+b),h0,h1,-e-.02,-e+.05,cm,'peint',bas=0,haut=0)
            S.q(s0,s1,h1-.1,h1,-e+.04,cm,'peint')
        elif t=='p':
            c=c or (112,70,42); S.q(s0,s1,h0,h1,-e,c,'peint'); 
            for g in(0,1):
                a=s0+w/2*g+.09;b=a+w/2-.18
                for u,v in((.25,.95),(1.1,min(2.2,h1-h0-.6))): S.box(a,b,h0+u,h0+v,-e,-e+.035,sh(c,1.12),'peint')
            S.q(m-.012,m+.012,h0,h1,-e+.002,sh(c,.3),'peint'); 
            if h1-h0>2.7: S.vitre(s0+.1,s1-.1,h0+2.45,h1-.1,-e+.01); S.q(s0,s1,h0+2.33,h0+2.45,-e+.04,sh(c,1.1),'peint')
        elif t=='m': S.q(s0,s1,h0,h1,-e,c or (120,122,120),'nervure')
        elif t=='r': S.q(s0,s1,h0,h1,-e+.08,c or (168,168,164),'rideau')
        elif t=='g': S.vitre(s0,s1,h0,h1,-e); S.croisee(s0,s1,h0,h1,-e+.03,(200,198,190),bat=max(2,round(w/.8))); S.rampe(s0,s1,h0,h1,-.06,(48,50,52),pas=.14)
        elif t=='n': S.q(s0,s1,h0,h1,-e-1.2,(20,20,21),'sombre'); S.tableau(s0,s1,h0,h1,e+1.2,sh(mur,.45),fm,d=-.0)
    def arche(S,c,r,y,haut,mur,arcs,fm='moellon',e=.5,b=.42,n=12):
        "arc plein cintre dans une baie rectangulaire c±r jusqu'à haut : écoinçons, intrados, claveaux de brique"
        for g in(-1,1):
            P=[(c+g*r*np.cos(np.pi/2*i/n),y+r*np.sin(np.pi/2*i/n)) for i in range(n+1)]; k=(r+b)/r
            for (a,u),(b_,v) in zip(P[:-1],P[1:]):
                S.poly([(a,u,0),(b_,v,0),(b_,haut,0),(a,haut,0)],(0,0,1),mur,fm); S.poly([(a,u,0),(b_,v,0),(b_,v,-e),(a,u,-e)],(-g,-1,0),sh(arcs,.7),'pierre'); q=lambda x,yy:(c+(x-c)*k,y+(yy-y)*k,.05); S.poly([(a,u,.05),(b_,v,.05),q(b_,v),q(a,u)],(0,0,1),sh(arcs,S.R.uniform(.88,1.1)),'pierre')
    def pignon(S,s,sens,prof,h,c,f='enduit',lignes=()):
        S.poly([(s,-1,0),(s,-1,-prof),(s,h,-prof),(s,h,0)],(sens,0,0),c,f)
    def toit(S,s0,s1,h,prof,c=(120,116,110)): S.poly([(s0,h,0),(s1,h,0),(s1,h,-prof),(s0,h,-prof)],(0,1,0),c,'beton')
