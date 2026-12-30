from lignes import *; import pickle
from scipy.ndimage import median_filter,gaussian_filter1d
SL=pickle.load(open('/tmp/SL.pkl','rb')); s,l,_=SL
l=gaussian_filter1d(median_filter(l,25,mode='nearest'),8,mode='nearest')-1.3
X,Z,tx,tz=frame('S',s); x=X-tz*l; z=Z+tx*l
d=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(z)))]; q=np.arange(0,d[-1]); x=np.interp(q,d,x);z=np.interp(q,d,z); x=gaussian_filter1d(x,5,mode='nearest');z=gaussian_filter1d(z,5,mode='nearest')
AX['G']=(q,x,z); pickle.dump((AX['G'],np.interp(q,d,s)),open('/home/claude/lyon3/axeG.pkl','wb')); print('long',q[-1])
if __name__=='__main__':
    im=[]; g=np.interp(q,d,s)
    for a in range(0,int(q[-1])-240,250):
        b=bande('G',a,a+250,-24,20,.14)
        for k in range(0,250,50): cv2.putText(b,f'{a+k}',(int(k/.14),14),0,.5,(0,255,255),1)
        for k in range(5): y=int((24+1.3+3.5*k)/.14); cv2.line(b,(0,y),(1790,y),(0,0,255) if k in(0,) else (0,160,255),1) if a%500==0 else None
        im+=[b,np.full((5,b.shape[1],3),255,np.uint8)]
    n=len(im)//2; cv2.imwrite('/tmp/b1.png',np.vstack(im[:n//2*2+0])); cv2.imwrite('/tmp/b2.png',np.vstack(im[n//2*2:]))
