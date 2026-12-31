import json,numpy as np
from scipy.ndimage import gaussian_filter1d as gf
R=np.array(json.load(open('geom.json'))); h=np.unwrap(R[:,2]); P=R[:,:2]; T=np.c_[np.sin(h),np.cos(h)]; N=np.c_[-T[:,1],T[:,0]]
# sens du côté droit : x=E, z=sud ; droite = (-tz, tx)
def lis(Q,s): g=lambda a:gf(a,s,axis=0,mode='wrap'); a=g(Q); return 2*a-g(a)
def zones(m,g=15):
    z=[]
    for s in np.nonzero(m)[0]:
        if z and s-z[-1][1]<=g: z[-1][1]=int(s)
        else: z.append([int(s),int(s)])
    return z
for nom,Q in(('axe',P),('file1',P+N*R[:,8:9]),('file0',P+N*R[:,7:8])):
    d=((lis(Q,12)-Q)*N).sum(1); r=np.abs(np.diff(d)); d[:60]=d[-60:]=0
    print(nom,[(a,b,int(100*np.abs(d[a:b+1]).max()),round(float(r[a:b].max() if b>a else 0),3)) for a,b in zones(np.abs(d)>.07)])
