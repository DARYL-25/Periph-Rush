# axe provisoire : tracé BD TOPO après 30900
from axe import S; import numpy as np,pickle
from scipy.ndimage import gaussian_filter1d as gf
G=pickle.load(open('/home/claude/lyon8/axeG.pkl','rb'))[0]; P,d,_=S; q=np.arange(0,d[-1],1.); x=gf(np.interp(q,d,P[:,0])-841700,6); z=gf(6516900-np.interp(q,d,P[:,1]),6); K=30700
i=np.hypot(x-G[1][K],z-G[2][K]).argmin(); 
def E(i,off=300): return np.hypot(x-G[1][K+off],z-G[2][K+off]).argmin()
off0=np.hypot(x[i]-G[1][K],z[i]-G[2][K]); a=np.r_[G[1][:K],x[i+1:]]; b=np.r_[G[2][:K],z[i+1:]]; j=np.hypot(a[31500:]-G[1][0],b[31500:]-G[2][0]).argmin()+31500
print('décalage',off0,'s = d +',K-i-1,'long',len(a),'début (s=0) à',j,np.hypot(a[j]-G[1][0],b[j]-G[2][0])); pickle.dump(((np.arange(len(a),dtype=float),a,b),None),open('/home/claude/lyon9/axeG.pkl','wb'))
