# axe du jeu prolongé : marquage gauche de la chaussée sud - 1,3 m ; raccord à l'ancien axe à s = 3290
from lignes import *; import sys; import pickle
from scipy.ndimage import median_filter,gaussian_filter1d
PR=[(520,-5.2),(600,-5.7),(800,-4.6),(850,-4.6),(945,-6.8),(1095,-6.7),(1120,-6.5),(1340,-5.7),(1450,-5.8),(1500,-7.3),(1590,-7.2),(1650,-7.6),(1700,-6.3),(1840,-6.0),(2000,-6.2),(2100,-6),(2190,-7),(2340,-6.5),(2450,-6),(2600,-5.4),(2840,-5.5),(2860,-5.9),(3090,-5.5),(3110,-5.7),(3200,-7),(3300,-6),(3350,-6.2),(3450,-4.7),(3590,-4.1),(3700,-4.4),(3840,-4.4),(3870,-5.1),(3940,-6.2),(4000,-6.2)]
if __name__=='__main__':
    s,l,r=ligne('S',525,3990,PR,1.4); print('réponse',np.percentile(r,[5,25,50]))
    l=gaussian_filter1d(median_filter(l,25,mode='nearest'),8,mode='nearest')-1.3
    X,Z,tx,tz=frame('S',s); x=X-tz*l; z=Z+tx*l
    G0,_=pickle.load(open('/home/claude/lyon/axeG.pkl','rb')); K=3290; i=np.hypot(x-G0[1][K],z-G0[2][K]).argmin(); print('écart au raccord',np.hypot(x-G0[1][K],z-G0[2][K]).min()); i+=6
    x=np.r_[G0[1][K-1],x[i:]];z=np.r_[G0[2][K-1],z[i:]]; d=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(z)))]
    t=np.arange(1,d[-1]); a=np.r_[G0[1][:K],np.interp(t,d,x)];b=np.r_[G0[2][:K],np.interp(t,d,z)]; q=np.arange(len(a)).astype(float); a5=gaussian_filter1d(a,5,mode='nearest');b5=gaussian_filter1d(b,5,mode='nearest'); w=np.clip((q-3262)/15,0,1); a=a*(1-w)+a5*w;b=b*(1-w)+b5*w; e=np.hypot(np.diff(a),np.diff(b)); print('pas',e[3200:].min(),e[3200:].max())
    G=(q,a,b); pickle.dump((G,None),open('/home/claude/lyon2/axeG.pkl','wb')); print('long',q[-1],'ancien 3303:',np.hypot(a[3280]-G0[1][3280],b[3280]-G0[2][3280]))
    AX['G']=G; im=[]
    for a_ in range(3200,6700,250) if 'im' in sys.argv else ():
        B=bande('G',a_,min(a_+250,q[-1]-2),-26,26,.13); B=cv2.copyMakeBorder(B,0,0,0,max(0,1924-B.shape[1]),cv2.BORDER_CONSTANT)[:,:1923]
        for k in range(0,250,50): cv2.putText(B,str(a_+k),(int(k/.13),16),0,.6,(0,255,255),2)
        for k in range(5): y=int((26+1.3+3.5*k)/.13); cv2.line(B,(0,y),(1923,y),(0,0,255) if k==0 else (0,160,255),1)
        im+=[B,np.full((4,B.shape[1],3),255,np.uint8)]
    if im: cv2.imwrite('/tmp/b1.jpg',np.vstack(im[:14]));cv2.imwrite('/tmp/b2.jpg',np.vstack(im[14:]))
