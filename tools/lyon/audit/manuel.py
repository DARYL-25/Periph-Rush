from chemins import *
M=charge(); C=pickle.load(open('chemins3.pkl','rb')); P0=chemins()
def mo(s,l,h,L,W=784):
    X,Z,tx,tz=[float(v[0]) for v in frame(G,np.array([float(s)]))]; c=pt(s,l)[0]; k=2*h/W; L=np.array(L,float); a=(L[:,0]-W/2)*k; b=(W/2-L[:,1])*k; return np.c_[c[0]-tz*a+tx*b,np.full(len(L),np.nan),c[1]+tx*a+tz*b]
def lisse(P,ref):
    from scipy.interpolate import PchipInterpolator as PI
    d=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,2])))]; t=np.arange(0,d[-1]+.01,2.); q=np.c_[PI(d,P[:,0])(t),np.zeros(len(t)),PI(d,P[:,2])(t)]; q[:,0]=gf(q[:,0],1.5,mode='nearest'); q[:,2]=gf(q[:,2],1.5,mode='nearest')
    from scipy.spatial import cKDTree; q[:,1]=ref[cKDTree(ref[:,[0,2]]).query(q[:,[0,2]])[1],1]; return q
c,d=C['Q:C'],C['Q:D']; tc=dens(c,2.); td=dens(d,2.); c,uc=tc; d,ud=td
sc,_=sl(c[:,0],c[:,2]); sd,_=sl(d[:,0],d[:,2])
R=74; cx_,cy_=432,380; an=np.radians(np.arange(180,361,20)); boucle=[(cx_+R*np.cos(a),cy_-R*np.sin(a)) for a in an]   # par le bas
boucle=[(cx_+R*np.cos(np.radians(a)),cy_-R*np.sin(np.radians(a))) for a in np.arange(172,372,20)]
top=mo(2550,20,45,[(353,100),(352,200),(353,290)]+boucle[:-1]+[(492,315),(440,228),(418,140),(397,60)])
bas=mo(3640,40,40,[(255,745),(290,670),(336,588),(420,505),(478,430),(540,350),(600,270),(655,190),(705,110)])
D0=mo(3640,40,40,[(672,110),(620,190),(565,270),(508,350),(446,430),(390,505),(318,588),(262,670),(232,740)])
ref=np.r_[c,d]; dm=d[(sd<3594)&(sd>2590)]; cm=c[(sc>2592)&(sc<3594)]
Y=lambda P:lisse(P,ref)
D1=Y(np.r_[D0,dm[4:8]*[1,np.nan,1]]) if 0 else Y(D0)
P=np.r_[D1,dm[3:-3],Y(top),cm[3:-3],Y(bas)]
P,_=dens(P,2.); P=np.c_[gf(P[:,0],2,mode='nearest'),P[:,1],gf(P[:,2],2,mode='nearest')]
C['Q:DC']=recale(P,M,rappel=.35,bas=4.,haut=3.)[0]; del C['Q:C'],C['Q:D']

def suite(n,manu,garde=None,debut=False,ref=None,**k):
    Q,t=dens(C[n],2.); Q=Q if garde is None else Q[(t>=garde[0])&(t<=garde[1])]; R=lisse(manu,Q if ref is None else ref); P=np.r_[R,Q] if debut else np.r_[Q,R]; P,_=dens(P,2.); P=np.c_[gf(P[:,0],1.5,mode='nearest'),P[:,1],gf(P[:,2],1.5,mode='nearest')]; C[n]=recale(P,M,**{**dict(rappel=.35,bas=3.5,haut=3.),**k})[0]
X6=mo(8560,50,50,[(393,195),(410,130),(423,65),(430,0),(436,-80),(442,-160),(446,-230)],644); suite('b:X6',X6,(0,150))
q,t=dens(C['b:X6'],2.)
X8=mo(10800,30,50,[(402,182),(414,150),(447,102),(487,52),(532,2),(590,-60),(650,-120)],644); suite('b:X8',X8,(0,48),ancre='début')
PA=mo(12240,40,60,[(318,164),(362,136),(420,112),(480,90),(545,66),(610,42),(680,16)],644); Q,t=dens(C['Q:PA'],2.); s_,l_=sl(Q[:,0],Q[:,2]); k=t[(s_>12262)&(l_>28)&(t>800)]; suite('Q:PA',PA,(0,float(k[0]) if len(k) else t[-1]-40))
# EA : de la bretelle au pont, puis la boucle
Q,t=dens(C['Q:EA'],2.); s_,l_=sl(Q[:,0],Q[:,2])
E1=mo(7745,-20,60,[(338,-160),(334,-60),(330,6),(327,56),(323,116),(318,176),(312,246),(306,300),(302,340)],644); i0=np.hypot(Q[:,0]-E1[-1,0],Q[:,2]-E1[-1,2]).argmin()+3
E3=mo(7280,-40,60,[(75,402),(130,342),(200,306),(268,300),(335,328),(385,388),(410,452),(424,520),(428,560)],644); i1=np.hypot(Q[:,0]-E3[0,0],Q[:,2]-E3[0,2]).argmin()-3
P=np.r_[lisse(E1,Q),Q[i0:i1],lisse(E3,Q)]; P,_=dens(P,2.); C['Q:EA']=recale(np.c_[gf(P[:,0],2,mode='nearest'),P[:,1],gf(P[:,2],2,mode='nearest')],M,rappel=.35,bas=3.,haut=5.)[0]
# B : même quai que A, dans l'autre sens
A,t=dens(C['Q:A'],2.); s_,l_=sl(A[:,0],A[:,2]); B0,tb=dens(P0['Q:B'],2.); sb,lb=sl(B0[:,0],B0[:,2]); g=np.gradient(np.c_[gf(A[:,0],3,mode='nearest'),gf(A[:,2],3,mode='nearest')],axis=0); g/=np.hypot(*g.T)[:,None]; Ag=np.c_[A[:,0]+g[:,1]*3.3,A[:,1],A[:,2]-g[:,0]*3.3]
Q=dens(C['Q:A'],2.)[0]
Ag[:,[0,2]]+=np.c_[-g[:,1],g[:,0]]*np.interp(s_,[285,296,312,325],[1.3,1.3,1.3,0])[:,None]
A[:,[0,2]]+=np.c_[-g[:,1],g[:,0]]*np.interp(s_,[285,296,312,325],[1.3,1.3,1.3,0])[:,None]; C['Q:A']=A.copy()
P=np.r_[Ag[s_>1672][::-1],B0[(sb<1655)&(sb>575)],Ag[s_<560][::-1]]; P,_=dens(P,2.); C['Q:B']=recale(np.c_[gf(P[:,0],3,mode='nearest'),P[:,1],gf(P[:,2],3,mode='nearest')],M,rappel=.15,bas=4.,haut=3.)[0]
pickle.dump(C,open('chemins4.pkl','wb'))
