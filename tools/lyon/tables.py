from bake import *; from scipy.ndimage import gaussian_filter1d as gf, median_filter as mf
p=np.load(D+'profils.npz'); s=p['s']; L=len(s); b=pickle.load(open(D+'bords.pkl','rb'))
A={k:p[f'l{k}']-GEO-H0 for k in(-13,-10,-6,-3,3,6,10,13)}
def trou(y,Z):
    y=y.copy(); k=np.ones(L,bool)
    for a,c in Z: k[a:c]=False
    y[~k]=np.interp(s[~k],s[k],y[k]); return y
OV=[(0,58),(286,330),(2520,2574),(2894,2911)]
hS=trou((A[3]+A[6])/2,OV); hS[:58]=np.linspace(-3.4,hS[60],58); hS=gf(mf(hS,31,mode='nearest'),9,mode='nearest')
def ext(q,a):  # etend a 0..L
    y=mf(q[1],21,mode='nearest'); return np.interp(s,q[0],y)
NI=ext(b[1],0); NO=ext(b[2],0); SR=ext(b[3],0)
# corrections relevées à la main sur l'orthophoto : bornes des zones illisibles (ombres, ponts, arbres)
def fixe(y,pts,a,c): k=(s>=a)&(s<=c); y[k]=np.interp(s[k],[q[0] for q in pts],[q[1] for q in pts])
fixe(NI,[(0,-.8),(150,-.8),(190,-2.6),(240,-6.4),(285,-9.2),(330,-7.7)],0,330)
fixe(NO,[(0,-8.4),(100,-8.5),(150,-9.6),(200,-14.8),(250,-18.5),(290,-20.3),(330,-19.3)],0,330)
fixe(NO,[(1690,-12.1),(1720,-15.2),(1765,-15.0),(1785,-13.8)],1690,1785)
fixe(NI,[(2400,-.6),(2450,-.8),(2600,-.9)],2400,2600); fixe(NO,[(2430,-13.6),(2460,-11.6),(2600,-11.5)],2430,2600)
fixe(SR,[(0,8.5),(100,8.7),(170,9.6),(215,9.4),(260,8.6),(300,8.3),(500,8.3),(552,8.3),(575,11.8),(800,11.8)],0,800)
fixe(SR,[(2150,11.0),(2203,11.6),(2212,15.2),(2360,15.3),(2392,14.9),(2400,11.9),(2430,11.6),(2700,11.4),(2750,11.2)],2150,2750)
NI=gf(NI,6);NO=gf(NO,6);SR=gf(SR,2.5)
# altitude de la chaussée nord : milieu
la=(NI+NO)/2; hN=np.empty(L); ks=sorted(k for k in A if k<0); 
for i in range(L): hN[i]=np.interp(la[i],ks,[A[k][i] for k in ks])
from ortho import frame
X,Z,tx,tz=frame(G,s)
hN=trou(hN,OV+[(130,480)])
d=json.load(open('/tmp/hn.json')) if os.path.exists('/tmp/hn.json') else None
hN=gf(mf(hN,31,mode='nearest'),9,mode='nearest')
np.savez(D+'tables.npz',s=s,hS=hS,hN=hN,NI=NI,NO=NO,SR=SR)
for a in range(0,3300,100): print(a,*[round(float(q[a]),2) for q in(hS,hN,NI,NO,SR)])
