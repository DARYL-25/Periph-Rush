import sys; from bake import *; from ortho import sample
B={b['nom']:b for b in pickle.load(open('/home/claude/lyon5/branches.pkl','rb'))}
im=[]
for a in sys.argv[1:]:
    n,i,r=a.split(','); P=B[n]['P']; m=P[int(i),:2]; r=float(r); N=800; g=np.linspace(-r,r,N); x,z=np.meshgrid(m[0]+g,m[1]+g); t=sample(x,z,2); f=lambda p:((p-m+r)/(2*r)*N*8).astype(np.int32)
    T=np.gradient(P[:,:2],axis=0);T/=np.hypot(*T.T)[:,None]; R=np.c_[-T[:,1],T[:,0]]
    for o in((0,) if B[n]['n']==1 else (-1.75,1.75)): cv2.polylines(t,[f(P[:,:2]+R*o)],False,(60,60,255),1,cv2.LINE_AA,3)
    im.append(t)
cv2.imwrite('/tmp/m.jpg',np.hstack(im))
for b in B.values(): y=b['P'][:,2]; dy=np.abs(np.diff(y)); print(b['nom'],'y',round(y[0],1),round(y[-1],1),'pente max',round(dy.max()/4*100,1),'% à',int(dy.argmax()),'/',len(y))
