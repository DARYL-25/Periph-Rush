# tabliers de Valvert : axes BD TOPO recalés en hauteur sur le LiDAR des culées
import json,numpy as np,pickle
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import gaussian_filter1d as gf
from tab9 import G,SOLR,x0,z0,D
R=json.load(open(D+'routes.json'))
def vz(x,z): return SOLR[np.clip(((np.asarray(z)-z0)*2).astype(int),0,SOLR.shape[0]-1),np.clip(((np.asarray(x)-x0)*2).astype(int),0,SOLR.shape[1]-1)]
def seg(a,b):
    for f in R:
        c=np.array(f['geometry']['coordinates'])
        for q in(c,c[::-1]):
            if np.hypot(*(q[0,:2]-a))<2.5 and np.hypot(*(q[-1,:2]-b))<2.5: return np.c_[q[:,0]-841700,q[:,2]-165,6516900-q[:,1]]
    raise KeyError((a,b))
def suite(p,sens):   # tronçon qui prolonge p (même route)
    o=[]
    for f in R:
        c=np.array(f['geometry']['coordinates']); c=np.c_[c[:,0]-841700,c[:,2]-165,6516900-c[:,1]]; e=p[-1] if sens>0 else p[0]; d=(p[-1]-p[-2]) if sens>0 else (p[0]-p[1])
        for q in(c,c[::-1]):
            if np.hypot(*(q[0]-e)[[0,2]])<.6:
                v=q[1]-q[0]; k=(v[0]*d[0]+v[2]*d[2])/(np.hypot(v[0],v[2])*np.hypot(d[0],d[2])+1e-9)
                if k>.8: o.append((k,q))
    return max(o,key=lambda t:t[0])[1] if o else None
def pont(a,b,mg,ext=26):
    p=seg(np.array(a),np.array(b)); u=suite(p,1); v=suite(p,-1); q=np.r_[v[::-1][:-1] if v is not None else p[:0],p,u[1:] if u is not None else p[:0]]
    d=np.r_[0,np.cumsum(np.hypot(np.diff(q[:,0]),np.diff(q[:,2])))]; i0=len(v)-1 if v is not None else 0; a0,a1=d[i0],d[i0+len(p)-1]; t=np.arange(max(0,a0-ext),min(d[-1],a1+ext),2.); X=gf(np.interp(t,d,q[:,0]),2.2,mode='nearest'); Z=gf(np.interp(t,d,q[:,2]),2.2,mode='nearest'); Y=gf(np.interp(t,d,q[:,1]),2.5,mode='nearest')
    tx,tz=np.gradient(X),np.gradient(Z); h=np.hypot(tx,tz); tx/=h;tz/=h; X+=-tz*mg; Z+=tx*mg; y=np.nanmedian([vz(X-tz*e,Z+tx*e) for e in(-2.5,-1.2,0,1.2,2.5)],0); e=y-Y; k=np.isfinite(e)&((t<a0-1)|(t>a1+1)); print('écarts',np.round(e[k],2)); f=np.interp(t,t[k],e[k]) if k.any() else 0; Y=gf(Y+f,2,mode='nearest'); return np.c_[X,Y,Z],t-a0,a1-a0
PONTS={'A':pont((839097,6520779),(839064,6520814),0),'B':pont((838879,6520704),(839031,6520636),0)}
if __name__=='__main__':
    from ortho import sample; import cv2
    im=[]
    for n,(P,t,L) in PONTS.items():
        s=np.arange(0,len(P)-1,.05); x=np.interp(s,np.arange(len(P)),P[:,0]);z=np.interp(s,np.arange(len(P)),P[:,2]); tx,tz=np.gradient(x),np.gradient(z);h=np.hypot(tx,tz);tx/=h;tz/=h;l=np.arange(-10,10,.1); I=sample(x[None]-tz[None]*l[:,None],z[None]+tx[None]*l[:,None]); print(n,len(P),L,P[0].round(1),P[-1].round(1),P[::8,1].round(1))
        for k in range(0,I.shape[1],200): cv2.putText(I,f'{t[0]+k*.1:.0f}',(k,12),0,.4,(0,255,255),1)
        for q in(-5,0,5): cv2.line(I,(0,int((q+10)*10)),(I.shape[1],int((q+10)*10)),(0,0,255),1)
        im.append(I)
    w=max(i.shape[1] for i in im); cv2.imwrite('/tmp/m.jpg',np.vstack([cv2.copyMakeBorder(i,0,5,0,w-i.shape[1],0) for i in im]))
