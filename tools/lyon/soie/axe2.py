# axe du jeu prolongé : marquage gauche de la chaussée sud - 1,3 m ; raccord à l'ancien axe à s = 3290
from lignes import *; import sys; import pickle
from scipy.ndimage import median_filter,gaussian_filter1d
PR=[(7100,-5.3),(7233,-6.6),(7420,-6),(7510,-4.8),(7720,-5),(8000,-4.5),(8140,-3.7),(8560,-4.1),(9000,-3.9),(9400,-3.6),(10000,-3.5),(10300,-3.7),(10660,-4.2),(10800,-4.6),(10960,-6),(11060,-6.9),(11100,-7)]
LIBRE=[(7100,7518)]
if __name__=='__main__':
    s,l,r=ligne('S',7100,int(AX['S'][0][-1])-60,PR,1.1); print('réponse',np.percentile(r,[5,25,50]))
    pr=np.interp(s,*np.array(PR).T); l=median_filter(l,25,mode='nearest')
    for a_,b_ in LIBRE: k=(s>=a_)&(s<=b_); l[k]=pr[k]
    l=gaussian_filter1d(l,7,mode='nearest')-1.3
    X,Z,tx,tz=frame('S',s); x=X-tz*l; z=Z+tx*l
    G0,_=pickle.load(open('/home/claude/lyon5/axeG.pkl','rb')); K=17940; i=np.hypot(x-G0[1][K],z-G0[2][K]).argmin(); print('écart au raccord',np.hypot(x-G0[1][K],z-G0[2][K]).min()); i+=30
    x=np.r_[G0[1][K-1],x[i:]];z=np.r_[G0[2][K-1],z[i:]]; d=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(z)))]
    t=np.arange(1,d[-1]); a=np.r_[G0[1][:K],np.interp(t,d,x)];b=np.r_[G0[2][:K],np.interp(t,d,z)]; q=np.arange(len(a)).astype(float); a5=gaussian_filter1d(a,5,mode='nearest');b5=gaussian_filter1d(b,5,mode='nearest'); w=np.clip((q-17925)/15,0,1); a=a*(1-w)+a5*w;b=b*(1-w)+b5*w; e=np.hypot(np.diff(a),np.diff(b)); print('pas',e[14000:-3].min(),e[14000:-3].max())
    G=(q,a,b); pickle.dump((G,None),open('/home/claude/lyon6/axeG.pkl','wb')); print('long',q[-1],'')
    AX['G']=G; im=[]
    for a_ in range(17900,int(q[-1]),250) if 'im' in sys.argv else ():
        B=bande('G',a_,min(a_+250,q[-1]-2),-26,26,.13); B=cv2.copyMakeBorder(B,0,0,0,max(0,1924-B.shape[1]),cv2.BORDER_CONSTANT)[:,:1923]
        for k in range(0,250,50): cv2.putText(B,str(a_+k),(int(k/.13),16),0,.6,(0,255,255),2)
        for k in range(5): y=int((26+1.3+3.5*k)/.13); cv2.line(B,(0,y),(1923,y),(0,0,255) if k==0 else (0,160,255),1)
        im+=[B,np.full((4,B.shape[1],3),255,np.uint8)]
    if im: cv2.imwrite('/tmp/b1.jpg',np.vstack(im[:16]));cv2.imwrite('/tmp/b2.jpg',np.vstack(im[16:]))
