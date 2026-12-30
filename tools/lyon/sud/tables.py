from bake import *; from scipy.ndimage import gaussian_filter1d as gf, median_filter as mf
p=np.load(D+'profils.npz'); s=p['s']; L=len(s); b=pickle.load(open(D+'bords.pkl','rb')); V=np.load('/home/claude/lyon/tables.npz')
A={k:p[f'l{k}']-GEO-H0 for k in(-17,-13,-10,-6,-3,3,6,10,13)}
for k in A: v=A[k].astype(float); ok=np.isfinite(v)&(np.abs(v)<60); A[k]=np.interp(s,s[ok],v[ok])
def trou(y,Z):
    y=y.copy(); k=np.ones(L,bool)
    for a,c in Z: k[a:c]=False
    y[~k]=np.interp(s[~k],s[k],y[k]); return y
OV=[(5452,5470),(6490,6521)]   # ponts au-dessus
C=np.stack([A[3],A[6]]); hS=trou(np.nanmedian(C,0),OV); hS=gf(mf(hS,41,mode='nearest'),10,mode='nearest')
ext=lambda q: np.interp(s,q[0],mf(q[1],21,mode='nearest'))
NI=ext(b[1]);NO=ext(b[2]);SR=ext(b[3])
def fixe(y,pts): a,c=pts[0][0],pts[-1][0]; k=(s>=a)&(s<=c); y[k]=np.interp(s[k],[q[0] for q in pts],[q[1] for q in pts])
SR=np.where(s<5900,11.25,SR); 
fixe(SR,[(4080,11.25),(4310,11.25),(4326,15.2),(4345,15.35),(4480,15.3),(4530,14.2),(4570,12.8),(4602,11.3)])
fixe(SR,[(5480,11.25),(5503,11.3),(5520,15.6),(5535,16.0),(5560,15.3),(5700,14.5),(5800,13.4),(5850,11.6),(5870,11.25)])
fixe(SR,[(6640,11.7),(6700,11.7)])
fixe(NI,[(5440,-4.45),(5480,-4.45)]);fixe(NI,[(6480,-2.8),(6530,-2.8)])
fixe(NO,[(4940,-12.0),(4965,-12.6),(5000,-14),(5035,-16.2),(5060,-16.9),(5110,-18),(5122,-18),(5140,-14.1),(5150,-14.0)])
fixe(NO,[(5395,-14.4),(5412,-18.5),(5440,-18.0),(5500,-17.6),(5540,-15.9),(5565,-14.8),(5600,-14.4)])
fixe(NO,[(5655,-14.6),(5690,-15.6),(5715,-16.3),(5740,-17.9),(5800,-18.2),(5862,-18.6),(5892,-19.0),(5908,-14.5),(5930,-14.3)])
fixe(NO,[(6365,-13.7),(6385,-18.6),(6450,-18.7),(6480,-17.5),(6560,-15.2),(6640,-15.4),(6700,-15.6)])
NI=gf(NI,6);NO=gf(NO,4);SR=gf(SR,3)
la=(NI+NO)/2; hN=np.empty(L); ks=sorted(k for k in A if k<0)
for i in range(L): hN[i]=np.interp(la[i],ks,[A[k][i] for k in ks])
hN=gf(mf(trou(hN,OV),41,mode='nearest'),10,mode='nearest')
o=dict(hS=hS,hN=hN,NI=NI,NO=NO,SR=SR); n=len(V['s']); w=np.clip((s-3180)/60,0,1)
for k in o: v=np.r_[V[k],np.full(max(0,L-n),V[k][-1])][:L]; print(k,'raccord',round(float(np.abs(o[k]-v)[3200:3250].mean()),3)); o[k]=v*(1-w)+np.nan_to_num(o[k])*w
np.savez(D+'tables.npz',s=s,**o)
for a in range(3100,6740,100): print(a,*[round(float(o[q][a]),2) for q in('hS','hN','NI','NO','SR')])
