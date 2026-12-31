# tables (profil en long, bords) du tunnel de Caluire au tunnel de la Duchère
import numpy as np,pickle
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import gaussian_filter1d as gf, median_filter as mf
from ortho import frame
D='/home/claude/lyon9/'; G=pickle.load(open(D+'axeG.pkl','rb'))[0]; L=len(G[0]); s=np.arange(L); V=np.load('/home/claude/lyon8/tables.npz'); RA=np.load(D+'raster.npz'); x0,z0=float(RA['x0']),float(RA['z0']); SOLR=RA['sol']; HAR=RA['haut']
def val(A,x,z): return A[np.clip(((z-z0)*2).astype(int),0,A.shape[0]-1),np.clip(((x-x0)*2).astype(int),0,A.shape[1]-1)]
def pt(q,l): X,Z,tx,tz=frame(G,q.astype(float)); return X-tz*l,Z+tx*l
P1=28221,28421; P2=29567,30000; PONT=[(29750,29768),(29806,29826),(29918,29932)]
def prof(l):
    y=np.full(L,np.nan)
    for a,b in(P1,P2):
        q=np.arange(a+3,b-2); v=np.nanmedian([val(SOLR,*pt(q,l+e)) for e in(-1.6,-.8,0,.8,1.6)],0); k=np.isfinite(v)
        for c,d in PONT: k&=~((q>c)&(q<d))
        v=np.interp(q,q[k],v[k]); y[q]=gf(mf(v,21,mode='nearest'),6,mode='nearest')
    return y
def longi(l,h0):
    y=prof(l); c=[(24880,h0),(24980,h0-.45),(25400,-1.6),(26400,-9.5),(27300,-17.6),(27700,-20.4),(27860,-18.2),(28040,-13.1),(28460,-.6),(28540,.7),(28700,1.4),(29150,1.2),(29380,1.6),(29490,3.),(30100,7.95),(30370,12.),(30700,16.),(31122,20)]
    c=[(a,b) for a,b in c]+[(int(q),float(y[q])) for a,b in(P1,P2) for q in np.arange(a+3,b-2,6)]; c=sorted(dict(c).items()); o=PI(*np.array(c,float).T)(np.arange(24880,L)); return gf(o,9,mode='nearest')
o={}
def ext(k,v): w=np.clip((np.arange(24880,L)-24880)/25,0,1); a=V[k][24880] if k in('hS','hN') else np.r_[V[k][24880:24930],np.full(L-24930,V[k][24929])][:L-24880]; o[k]=np.r_[V[k][:24880],a*(1-w)+v*w]
q=np.arange(24880,L); I=lambda P:np.interp(q,*np.array(P,float).T)
ext('hS',longi(4.6,V['hS'][24880])); ext('hN',longi(-5.5,V['hN'][24880]))
ext('NI',I([(24900,-.4),(28160,-.4),(28221,-4),(28240,-3.6),(28260,-2.2),(28280,-1.4),(28300,-1.2),(28330,-1.3),(28360,-2.4),(28390,-4.3),(28421,-5.3),(28470,-.5),(29500,-.4),(29600,-.5),(29650,-.4),(29760,-.35),(29823,-.6),(29900,-.7),(30000,-.9),(31122,-.9)]))
ext('NO',I([(24900,-7.8),(28160,-7.8),(28221,-11),(28286,-11.6),(28310,-12),(28340,-13),(28361,-14.4),(28366,-10.3),(28400,-12),(28421,-12.7),(28470,-7.6),(29500,-7.6),(29560,-10.4),(29590,-11),(29610,-11.5),(29640,-12.5),(29645,-7.4),(29690,-7.2),(29750,-7.),(29770,-7.3),(29830,-7.1),(29900,-7.1),(30000,-7.4),(31122,-7.4)]))
ext('SR',I([(24880,12.),(24960,11.5),(25045,8.1),(28175,8.1),(28221,9.6),(28250,10.9),(28280,12.4),(28296,13.4),(28301,8.2),(28360,8.4),(28421,8.9),(28460,8.1),(29470,8.1),(29505,11.2),(29567,11.4),(29600,12.5),(29609,12.9),(29613,9.),(29660,8.3),(29740,8.),(29850,7.9),(30000,8.),(30085,8.1),(30095,11.6),(31122,11.4)]))
ext('BR',I([(24880,13.6),(25060,9.35),(28165,9.35),(28221,10.5),(28250,12.2),(28290,14.6),(28311,15.6),(28316,10.1),(28340,10),(28421,10.2),(28440,9.35),(29468,9.35),(29502,11.75),(29567,11.8),(29600,13.2),(29636,14.8),(29641,9.3),(29660,9.9),(29752,9.9),(29765,8.3),(29810,8.2),(29824,9.9),(29922,9.9),(29930,8.9),(30014,9.1),(30070,12.4),(30110,12.9),(31122,12.9)]))
np.savez(D+'tables.npz',s=s.astype(float),**o)
if __name__=='__main__':
    for a in list(range(24870,28200,250))+list(range(28200,28440,20))+list(range(28500,29560,150))+list(range(29560,30020,20))+[30300,30700,31100]: print(a,*[round(float(o[k][a]),2) for k in('hS','hN','NI','NO','SR','BR')],'%',round(float(o['hS'][a+5]-o['hS'][a-5])*10,1),end=' | ')
