from monde import *
import scipy.ndimage as nd
q=np.load('/tmp/sn.npz'); x,z,y=q['x'],q['z'],q['y']; M=charge(344,358,loin=False); tx=np.gradient(x);tz=np.gradient(z);h=np.hypot(tx,tz);tx/=h;tz/=h
o=np.full(len(x),np.nan)
for i in range(len(x)):
    v=[]
    for a in(-1.2,1.2):
        for b in(-.7,.7):
            c,g=sol(*M,x[i]+tx[i]*a-tz[i]*b,z[i]+tz[i]*a+tx[i]*b,y[i],.9)
            if c>=0 and abs(g-y[i])<1.6: v.append(g)
    if len(v)>=2: o[i]=np.median(v)
k=np.isfinite(o); m_=nd.median_filter(np.interp(np.arange(len(o)),np.nonzero(k)[0],o[k]),11,mode='nearest'); k&=abs(o-m_)<.3; print(len(o),k.sum()); K_=np.nonzero(k)[0]; n_=np.arange(len(o)); e=o-y
if len(K_)==0: np.save('/tmp/sn2.npy',y); sys.exit()
d_=np.abs(n_[:,None]-K_[None]).min(1); e2=np.interp(n_,K_,e[K_])*np.clip(1-(d_-8)/8,0,1); np.save('/tmp/sn2.npy',y+nd.gaussian_filter1d(e2,.8,mode='nearest'))