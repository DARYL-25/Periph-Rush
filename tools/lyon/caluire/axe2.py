# axe prolongé dans les tunnels (tracé BD TOPO) et calé sur le marquage gauche dans les deux parties à ciel ouvert
from lignes import *; import pickle,sys
from scipy.ndimage import median_filter,gaussian_filter1d
from scipy.interpolate import PchipInterpolator as PI
PA=[(4114,-4.7),(4160,-4.7),(4220,-4.4),(4270,-4.2),(4311,-4.)]; PB=[(5462,-2.9),(5600,-3.),(5643,-3.),(5735,-2.7),(5800,-4.2),(5825,-4.6),(5892,-5.2)]
if __name__=='__main__':
    LA=[ligne('S',P[0][0]+1,P[-1][0],P,1.1) for P in(PA,PB)]
    for s,l,r in LA: print('réponse',np.percentile(r,[5,25,50]),[(int(a),round(float(b),2)) for a,b in zip(s,l)][::25])
    if 'im' in sys.argv: apercu('S',4110,4310,-12,12,[(LA[0],(0,0,255))],'/tmp/a.png',.12,200); apercu('S',5460,5890,-12,12,[(LA[1],(0,0,255))],'/tmp/b.png',.12,215); a,b=cv2.imread('/tmp/a.png'),cv2.imread('/tmp/b.png'); w=max(a.shape[1],b.shape[1]); cv2.imwrite('/tmp/m.jpg',np.vstack([cv2.copyMakeBorder(q,0,0,0,w-q.shape[1],cv2.BORDER_CONSTANT) for q in(a,b)]))
    s_,l_,r_=LA[1]; l_=np.where(s_<5512,-2.62,np.where(s_>5862,-4.95-(s_-5862)*.004,l_)); LA[1]=(s_,l_,r_)
    fl=lambda l:gaussian_filter1d(median_filter(l,15,mode='nearest'),6,mode='nearest')-1.3
    K=24880; G0,_=pickle.load(open('/home/claude/lyon7/axeG.pkl','rb')); P,d,_=S; X,Z,tx,tz=frame('S',np.arange(0,1500.)); i=np.hypot(X-G0[1][K],Z-G0[2][K]).argmin(); l0=-(tz[i]*(G0[1][K]-X[i])-tx[i]*(G0[2][K]-Z[i])); print('raccord',i,l0)
    q=np.arange(i+40,7030.); ks=[i,i+60]; kv=[l0,l0]
    for s,l,_ in LA: f=fl(l); ks+=list(s[::10])+[s[-1]]; kv+=list(f[::10])+[f[-1]]
    ks+=[7030]; kv+=[-5.4]; o=np.argsort(ks); ks=np.array(ks,float)[o]; kv=np.array(kv)[o]; ks,u=np.unique(ks,return_index=True); lat=PI(ks,kv[u])(q)
    X,Z,tx,tz=frame('S',q); x=X-tz*lat; z=Z+tx*lat; x=gaussian_filter1d(x,8,mode='nearest'); z=gaussian_filter1d(z,8,mode='nearest')
    x=np.r_[G0[1][K-1],x]; z=np.r_[G0[2][K-1],z]; c=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(z)))]; t=np.arange(1,c[-1]); a=np.r_[G0[1][:K],np.interp(t,c,x)]; b=np.r_[G0[2][:K],np.interp(t,c,z)]
    w=np.clip((np.arange(len(a))-24850)/15.,0,1); a=a*(1-w)+gaussian_filter1d(a,12,mode='nearest')*w; b=b*(1-w)+gaussian_filter1d(b,12,mode='nearest')*w
    # abscisse rétablie à pas de 1 m
    c=np.r_[0,np.cumsum(np.hypot(np.diff(a[K-60:]),np.diff(b[K-60:])))]; t=np.arange(0,c[-1]); a=np.r_[a[:K-60],np.interp(t,c,a[K-60:])]; b=np.r_[b[:K-60],np.interp(t,c,b[K-60:])]
    G=(np.arange(len(a),dtype=float),a,b); pickle.dump((G,None),open('/home/claude/lyon8/axeG.pkl','wb')); print('long',len(a))
    th=np.unwrap(np.arctan2(np.gradient(b),np.gradient(a))); k=np.abs(np.gradient(gaussian_filter1d(th,8)))[24700:]; print('rayon mini',1/k.max(),24700+k.argmax())
    for m in(4113,4312,5460,5645,5715,5893): X,Z,_,_=frame('S',np.array([float(m)])); print(m,np.hypot(a-X[0],b-Z[0])[24000:].argmin()+24000,end=' | ')
