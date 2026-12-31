# profils et bords de chaussée (relevé orthophoto) du tronçon est ; en deçà de 6650 : tables de la v70
from bake import *; from scipy.ndimage import gaussian_filter1d as gf, median_filter as mf; import releve as R_
p=np.load(D+'profils.npz'); s=p['s']; L=len(s); V=np.load(D+'tables_v77.npz')
A={k:p[f'l{k}']-GEO-H0 for k in(-17,-13,-10,-6,-3,3,6,10,13,17,20,23,26)}
for k in A: v=A[k].astype(float); ok=np.isfinite(v)&(np.abs(v)<60); A[k]=np.interp(s,s[ok],v[ok])
def trou(y,Z):
    y=y.copy(); k=np.ones(L,bool)
    for a,c in Z: k[a:c]=False
    y[~k]=np.interp(s[~k],s[k],y[k]); return y
C=np.stack([A[3],A[6]]); hS=trou(np.nanmin(C,0),R_.OV); hS=gf(mf(hS,31,mode='nearest'),8,mode='nearest')
f=lambda P,sig: gf(R_.I(P,s),sig)
NI=f(R_.NI,2);NO=f(R_.NO,2);SR=f(R_.SR,2);BR=f(R_.BR,2)
la=(NI+NO)/2; hN=np.empty(L); ks=sorted(k for k in A if k<0)
for i in range(L): hN[i]=np.interp(la[i],ks,[A[k][i] for k in ks])
hN=gf(mf(trou(hN,R_.OV),31,mode='nearest'),8,mode='nearest')
o=dict(hS=hS,hN=hN,NI=NI,NO=NO,SR=SR); _e=np.arange(L); _t=_e>24484; hS[_t]=hS[24484]-.0045*(_e[_t]-24484); hN[_t]=hN[24484]-.0045*(_e[_t]-24484)
n=len(V['s']); w=np.clip((s-20940)/40,0,1)
for k in o: v=np.r_[V[k],np.full(max(0,L-n),V[k][-1])][:L]; print(k,'raccord',round(float(np.abs(o[k]-v)[20940:20990].mean()),3)); o[k]=v*(1-w)+o[k]*w
np.savez(D+'tables.npz',s=s,BR=np.where(s<20990,np.r_[V['BR'],np.full(max(0,L-n),V['BR'][-1])][:L],BR),**o)
sol5=p['sol']
if __name__=='__main__':
    for a in range(20900,L-1,50): print(a,*[round(float(o[q][a]),2) for q in('hS','hN','NI','NO','SR')],'sol',round(float(sol5[a]),1),'pente%',round(float(o['hS'][min(L-1,a+10)]-o['hS'][a-10])*5,1))
