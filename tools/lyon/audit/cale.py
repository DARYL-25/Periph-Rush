from monde import *
import scipy.ndimage as nd
q=np.load('/tmp/sn.npz'); x,z,y=q['x'],q['z'],q['y']; M=charge(178,210,loin=False); tx=np.gradient(x);tz=np.gradient(z);h=np.hypot(tx,tz);tx/=h;tz/=h
o=np.full(len(x),np.nan)
for i in range(len(x)):
    v=[]
    for a in(-1.2,1.2):
        for b in(-.7,.7):
            c,g=sol(*M,x[i]+tx[i]*a-tz[i]*b,z[i]+tz[i]*a+tx[i]*b,y[i],.9)
            if c==1 and abs(g-y[i])<1.2: v.append(g)
    if len(v)>=2: o[i]=np.median(v)
k=np.isfinite(o); m_=nd.median_filter(np.interp(np.arange(len(o)),np.nonzero(k)[0],o[k]),11,mode='nearest'); k&=abs(o-m_)<.3; print(len(o),k.sum()); o=np.interp(np.arange(len(o)),np.nonzero(k)[0],o[k]); np.save('/tmp/sn2.npy',nd.gaussian_filter1d(o,.8,mode='nearest'))
