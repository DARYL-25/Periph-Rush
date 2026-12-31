# tables (profil, bords) : fin du tunnel de Fourvière → Saône → Perrache → départ (s 34900 → 35793 ≡ 0) ; cotes des tabliers lues dans le LiDAR
import numpy as np,pickle,json,re
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import gaussian_filter1d as gf, median_filter as mf
from ortho import frame
D='/home/claude/lyon10/'; G=pickle.load(open(D+'axeG.pkl','rb'))[0]; L=len(G[0]); s=np.arange(L); V=np.load('/home/claude/lyon9/tables.npz'); RA=np.load(D+'raster.npz'); x0,z0=float(RA['x0']),float(RA['z0']); SOLR=RA['sol']; HAR=RA['haut']; S0=34900; FIN=35793
def val(A,x,z): return A[np.clip(((z-z0)*2).astype(int),0,A.shape[0]-1),np.clip(((x-x0)*2).astype(int),0,A.shape[1]-1)]
def pt(q,l): X,Z,tx,tz=frame(G,np.asarray(q,float)); return X-tz*l,Z+tx*l
P=np.load(D+'pts_fin.npy',mmap_mode='r')
def prof(l,a,b):
    k=(np.abs(P[:,1]-l)<1.6)&(P[:,0]>a-2)&(P[:,0]<b+2)&np.isin(P[:,3],(1,2)); q=np.arange(a,b); p=np.asarray(P[k]); o=np.array([np.median(p[np.abs(p[:,0]-u)<2.5,2]) if (np.abs(p[:,0]-u)<2.5).sum()>4 else np.nan for u in q]); return q,o
def I(A,q): return np.interp(q,*np.array(A,float).T)
q=np.arange(S0,L); o={}
J=json.loads(re.search(r'LY_TAB = (.*?);\n',open('/home/claude/periph-rush/js/lyon-data.js').read())[1])
def longi(l,av,bat):
    a,v=prof(l,35075,35532); v=mf(np.interp(a,a[np.isfinite(v)],v[np.isfinite(v)]),31,mode='nearest'); c={S0-1:av,34950:8.9+(av-9.4)*0,35030:8.35}; c.update({int(x):float(y) for x,y in zip(a[4::8],v[4::8])}); c.update(bat); k=sorted(c); return gf(PI(np.array(k,float),np.array([c[x] for x in k]))(np.arange(S0,L)),7,mode='nearest')
def ext(k,v): w=np.clip((q-S0)/20,0,1); o[k]=np.r_[V[k][:S0],V[k][S0-1]*(1-w)+v*w]
dep={35540:1.45,35580:.05,35620:-1.15,35660:-2.1,35700:-2.8,35740:-3.2,35770:-3.35}
hs=longi(5.,V['hS'][S0-1],{**dep,35793:J['hS'][0],35798:J['hS'][1],35803:J['hS'][2],35813:J['hS'][4]}); e=(q>=35780); w=np.clip((q-35780)/13,0,1); ref=np.interp(q-FIN,np.arange(0,60,5),J['hS'][:12]); hs=np.where(e,hs*(1-w)+ref*w,hs); ext('hS',hs)
ext('hN',longi(-4.5,V['hN'][S0-1],{**{k:v+.02 for k,v in dep.items()},35793:-3.3,35813:-3.05}))
ext('NI',I([(34900,-.4),(34960,-.4),(35062,-9),(35075,-8.7),(35100,-6.8),(35120,-5.9),(35130,-5.2),(35140,-4.7),(35150,-4),(35160,-2.6),(35170,-1.6),(35182,-1.15),(35325,-.9),(35440,-.4),(35500,-.6),(35520,-1.2),(35540,-1.9),(35560,-1.5),(35600,-.8),(L,-.8)],q))
ext('NO',I([(34900,-7.6),(34960,-7.6),(35062,-19.6),(35080,-19.4),(35105,-18.6),(35125,-14.),(35140,-12.2),(35200,-11.7),(35320,-11.4),(35340,-12.6),(35385,-13.4),(35397,-13.),(35402,-7.5),(35440,-7.),(35530,-7.3),(35600,-7.4),(35780,-7.),(35793,-6.8),(L,-6.8)],q))
ext('SR',I([(34900,8.1),(35040,8.6),(35062,9.),(35090,9.1),(35115,8.9),(35130,8.1),(35145,8.2),(35160,8.7),(35175,10.5),(35187,11.3),(35300,11.5),(35318,12.6),(35331,14.8),(35333,7.9),(35440,8.),(35455,8.7),(35470,10.4),(35482,11.9),(35500,13.2),(35519,14.2),(35521,8.4),(35560,8.4),(35600,8.4),(L,8.5)],q))
ext('BR',I([(34900,9.1),(35045,9.6),(35061,10.6),(35064,11.8),(35079,15.),(35081,9.8),(35115,9.9),(35130,9.),(35150,9.3),(35162,10.),(35175,11.6),(35187,12.2),(35300,12.4),(35318,13.5),(35331,15.8),(35333,8.6),(35448,8.6),(35456,9.6),(35470,11.4),(35482,12.8),(35500,14.),(35519,15.),(35521,8.8),(35540,8.9),(35600,9.4),(35780,9.8),(L,J['BR'][0])],q))
ext('BL',I([(34900,.55),(35062,.75),(35080,.6),(35130,.45),(35540,.55),(35600,.62),(L,.62)],q))
np.savez(D+'tables.npz',s=s.astype(float),**o)
if __name__=='__main__':
    for a in list(range(34900,35060,40))+list(range(35060,35540,15))+list(range(35540,35800,20)): print(a,*[round(float(o[k][a]),2) for k in('hS','hN','NI','NO','SR','BR','BL')],'%',round(float(o['hS'][min(a+5,L-1)]-o['hS'][a-5])*10,1),end=' | ')
