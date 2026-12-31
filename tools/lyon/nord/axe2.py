# axe du jeu prolongé : marquage gauche de la chaussée sud - 1,3 m ; raccord à l'ancien axe à s = 3290
from lignes import *; import sys; import pickle
from scipy.ndimage import median_filter,gaussian_filter1d
PR=[(10250,-3.7),(10440,-3.9),(10600,-3.5),(10750,-3.1),(10850,-3.6),(10900,-5),(10950,-6.7),(11000,-6.8),(11050,-5.8),(11150,-5.2),(11200,-6.1),(11300,-7.1),(11450,-7.1),(11500,-6.4),(11600,-6.3),(11650,-5.4),(11750,-4.7),(11800,-4.4),(12000,-4.75),(12100,-4.75),(12400,-4.3),(12500,-3.1),(12700,-2.6),(13000,-2.5),(13150,-2.6),(13210,-2.7),(13300,-3.2),(13480,-5.3),(13600,-4.2),(13700,-3.7),(14700,-3.7)]
LIBRE=[(10340,10350),(13160,13490),(13790,14700)]
if __name__=='__main__':
    s,l,r=ligne('S',10250,14300,PR,.8); print('réponse',np.percentile(r,[5,25,50]))
    pr=np.interp(s,*np.array(PR).T); l=median_filter(l,25,mode='nearest')
    for a_,b_ in LIBRE: k=(s>=a_)&(s<=b_); l[k]=pr[k]
    l=gaussian_filter1d(l,7,mode='nearest')-1.3
    X,Z,tx,tz=frame('S',s); x=X-tz*l; z=Z+tx*l
    G0,_=pickle.load(open('/home/claude/lyon6/axeG.pkl','rb')); K=21040; i=np.hypot(x-G0[1][K],z-G0[2][K]).argmin(); print('écart au raccord',np.hypot(x-G0[1][K],z-G0[2][K]).min()); i+=30
    x=np.r_[G0[1][K-1],x[i:]];z=np.r_[G0[2][K-1],z[i:]]; d=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(z)))]
    t=np.arange(1,d[-1]); a=np.r_[G0[1][:K],np.interp(t,d,x)];b=np.r_[G0[2][:K],np.interp(t,d,z)]; q=np.arange(len(a)).astype(float); a5=gaussian_filter1d(a,5,mode='nearest');b5=gaussian_filter1d(b,5,mode='nearest'); w=np.clip((q-21025)/15,0,1); a=a*(1-w)+a5*w;b=b*(1-w)+b5*w; a2=gaussian_filter1d(a,28,mode='nearest');b2=gaussian_filter1d(b,28,mode='nearest'); w=np.clip((q-23730)/60,0,1)*np.clip((24240-q)/60,0,1); w=w*w*(3-2*w); a=a*(1-w)+a2*w;b=b*(1-w)+b2*w; e=np.hypot(np.diff(a),np.diff(b)); print('pas',e[14000:-3].min(),e[14000:-3].max())
    G=(q,a,b); pickle.dump((G,None),open('/home/claude/lyon7/axeG.pkl','wb')); print('long',q[-1],'')
    AX['G']=G; im=[]
    for a_ in range(21000,int(q[-1]),250) if 'im' in sys.argv else ():
        B=bande('G',a_,min(a_+250,q[-1]-2),-26,26,.13); B=cv2.copyMakeBorder(B,0,0,0,max(0,1924-B.shape[1]),cv2.BORDER_CONSTANT)[:,:1923]
        for k in range(0,250,50): cv2.putText(B,str(a_+k),(int(k/.13),16),0,.6,(0,255,255),2)
        for k in range(5): y=int((26+1.3+3.5*k)/.13); cv2.line(B,(0,y),(1923,y),(0,0,255) if k==0 else (0,160,255),1)
        im+=[B,np.full((4,B.shape[1],3),255,np.uint8)]
    if im: cv2.imwrite('/tmp/b1.jpg',np.vstack(im[:16]));cv2.imwrite('/tmp/b2.jpg',np.vstack(im[16:]))
