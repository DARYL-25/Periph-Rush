from branches import *; import cv2
GL={'A7':(7215,[(7215,0),(7230,1.4),(7240,2.9),(7250,4.7),(7260,5.9),(7270,6.6),(7285,7),(7300,8),(7310,10),(7320,12.6),(7330,16.5),(7340,21),(7350,27)]),'LC':(9830,[(9830,0),(9835,.6),(9850,2.1),(9860,3.3),(9870,4.5),(9880,5.8),(9890,6.4),(9905,6.9),(9930,7),(9950,8),(9970,11.4),(9985,15.5),(9995,19.5)]),'D383':(7870,[(7870,0),(7880,-1),(7890,-2.7),(7910,-4.2),(7930,-5.5),(7950,-6.3),(7962,-7)])}
def lz(L,s): a=np.array(L,float); return np.interp(s,a[:,0],a[:,1])
B=[]
def fin(nom,kind,n,A,T,s0,**k):
    "A : partie connue (x,z), T : filaire ; sens de marche"
    if kind=='part': Q=joint(A,T); C=np.r_[np.c_[A,np.full(len(A),np.nan)],Q]
    else: Q=joint(A[::-1],T)[::-1]; C=np.r_[Q,np.c_[A,np.full(len(A),np.nan)]]
    C[C[:,2]<-60,2]=np.nan
    C[:,2]=np.interp(np.arange(len(C)),np.flatnonzero(~np.isnan(C[:,2])),C[~np.isnan(C[:,2]),2]) if np.isnan(C[:,2]).any() else C[:,2]
    # sur la partie connue la cote de départ vient de l'axe
    s,l=sl(C[:,0],C[:,1]); m=np.zeros(len(C),bool); m[:len(A)]=kind=='part'; 
    if kind!='part': m[-len(A):]=True
    C[m,2]=tabl[np.clip(s[m],0,len(tabl)-1).astype(int)]
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(C[:,:2],axis=0).T))]; t=np.arange(0,d[-1],4.); P=np.c_[[np.interp(t,d,C[:,j]) for j in range(3)]].T
    for j in(0,1): 
        g=gf(P[:,j],1.6,mode='nearest'); w=np.clip(np.minimum(np.arange(len(P)),np.arange(len(P))[::-1])/4,0,1); P[:,j]=P[:,j]*(1-w)+g*w
    h,ok=pose(P); print(nom,kind,'long',round(d[-1]),'posé',round(ok.mean(),2),'écart topo',round(float(np.median((h-P[:,2])[ok])),2) if ok.any() else ''); 
    from scipy.ndimage import median_filter as mf
    i=np.arange(len(P)); z=gf(P[:,2],3,mode='nearest'); h2=np.where(ok,h,np.nan); y=np.interp(i,i[ok],h2[ok]); y=mf(y,7,mode='nearest'); y=np.where(np.abs(y-z)<2.6,y,z)
    kk=(i<len(A)/2) if kind=='part' else (i>len(P)-len(A)/2); y[kk]=np.where(ok[kk]&(np.abs(h[kk]-P[kk,2])<1.6),h[kk],P[kk,2]) if s0>10700 else P[kk,2]
    for _ in range(60): d=np.diff(y); e=np.clip(np.abs(d)-.3,0,None)*np.sign(d)/2; y[:-1]+=e; y[1:]-=e
    P[:,2]=gf(y,1.5,mode='nearest'); B.append(dict(nom=nom,k=kind,n=n,s0=s0,P=P,**k))
def dirA(A,arr=False): v=(A[0]-A[min(8,len(A)-1)]) if arr else (A[-1]-A[-min(9,len(A))]); return v/np.hypot(*v)
for i,q in enumerate(SO):
    if q['n']<10700: continue
    P=np.array([[a or np.nan for a in p] for p in q['P']],float); e=P[-1,0]; s=np.arange(q['n'],e,2.); c=(np.interp(s,P[:,0],P[:,1])+np.interp(s,P[:,0],P[:,2]))/2; A=W(s,c); fin('X%d'%i,'part',1,A,suit(A[-1],dirA(A),720 if q['n']<11000 else 650,libre=q['n']>11000),q['n'],x=i)
src=open('quai_def.py').read()
QU=[(11536,13.8)],[(13440,16.4),(13484,13.9)],[(13760,16.6),(13804,14)]
for i,m in enumerate(re.findall(r'^E\d=entree\((\[.*?\]),(\[.*?\]),',src,re.M)):
    ga,dr=[np.array(Q3.smooth(eval(x))) for x in m]; s=np.arange(max(ga[0,0],dr[0,0]),ga[-1,0],2.); c=(np.interp(s,*ga.T)+np.interp(s,*dr.T))/2
    s=np.r_[s,[a for a,_ in QU[i]]]; c=np.r_[c,[a for _,a in QU[i]]]; t=np.arange(s[0],s[-1]+.1,2.); from scipy.interpolate import PchipInterpolator as PI_; c=PI_(s,c)(t); A=W(t,c); fin('E%d'%(i+5),'arr',1,A,suit(A[0],-dirA(A,True),300,True,True),float(t[-1]))
t=np.arange(13100,13264,2.); c=np.interp(t,[13100,13190,13225,13262],[16.6,15.9,14.9,13.7]); A=W(t,c); fin('E8','arr',1,A,suit(A[0],-dirA(A,True),300,True,True),13262.)
pickle.dump([b for b in pickle.load(open('/home/claude/lyon3/branches.pkl','rb'))]+B,open('/home/claude/lyon4/branches.pkl','wb'))
# contrôle : vue de dessus
from ortho import sample
im=[]
for b in B:
    P=b['P']; m=(P[:,:2].min(0)+P[:,:2].max(0))/2; r=max(np.ptp(P[:,0]),np.ptp(P[:,1]))/2+15; N=560; g=np.linspace(-r,r,N); x,z=np.meshgrid(m[0]+g,m[1]+g); t=sample(x,z,4) ; f=lambda p:((p-m+r)/(2*r)*N*8).astype(np.int32)
    k=np.hypot(G[1]-m[0],G[2]-m[1])<r*1.5; cv2.polylines(t,[f(np.c_[G[1][k],G[2][k]])],False,(0,255,255),1,cv2.LINE_AA,3); cv2.polylines(t,[f(P[:,:2])],False,(60,60,255),2,cv2.LINE_AA,3); cv2.putText(t,f"{b['nom']} {b['k']} {int(b['s0'])}",(8,24),0,.7,(255,255,255),2); im.append(t)
while len(im)%5: im.append(im[0]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(im[k:k+5]) for k in range(0,len(im),5)]),[1,85])
