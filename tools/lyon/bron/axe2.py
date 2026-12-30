# axe du jeu prolongé : marquage gauche de la chaussée sud - 1,3 m ; raccord à l'ancien axe à s = 3290
from lignes import *; import sys; import pickle
from scipy.ndimage import median_filter,gaussian_filter1d
PR=[(3200,-6.4),(3440,-6.8),(3480,-6.3),(3550,-4.7),(3600,-5.6),(3700,-5),(3850,-5),(3963,-5.2),(4060,-6),(4133,-7.2),(4283,-5.4),(4383,-5.8),(4483,-6.1),(4683,-5),(4783,-5.8),(4883,-5.4),(4983,-4.5),(5143,-4.7),(5168,-5.4),(5218,-7.6),(5243,-8.5),(5283,-8.3),(5383,-7),(5583,-7.8),(5683,-6.3),(5783,-4.9),(5983,-4.7),(6283,-4.9),(6783,-4.7),(7083,-5.2),(7233,-6.6),(7420,-6.6)]
LIBRE=[(5143,5250)]
if __name__=='__main__':
    s,l,r=ligne('S',3200,int(AX['S'][0][-1])-60,PR,1.1); print('réponse',np.percentile(r,[5,25,50]))
    pr=np.interp(s,*np.array(PR).T); l=median_filter(l,25,mode='nearest')
    for a_,b_ in LIBRE: k=(s>=a_)&(s<=b_); l[k]=pr[k]
    l=gaussian_filter1d(l,7,mode='nearest')-1.3
    X,Z,tx,tz=frame('S',s); x=X-tz*l; z=Z+tx*l
    G0,_=pickle.load(open('/home/claude/lyon4/axeG.pkl','rb')); K=14060; i=np.hypot(x-G0[1][K],z-G0[2][K]).argmin(); print('écart au raccord',np.hypot(x-G0[1][K],z-G0[2][K]).min()); i+=4
    x=np.r_[G0[1][K-1],x[i:]];z=np.r_[G0[2][K-1],z[i:]]; d=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(z)))]
    t=np.arange(1,d[-1]); a=np.r_[G0[1][:K],np.interp(t,d,x)];b=np.r_[G0[2][:K],np.interp(t,d,z)]; q=np.arange(len(a)).astype(float); a5=gaussian_filter1d(a,5,mode='nearest');b5=gaussian_filter1d(b,5,mode='nearest'); w=np.clip((q-14040)/15,0,1); a=a*(1-w)+a5*w;b=b*(1-w)+b5*w; e=np.hypot(np.diff(a),np.diff(b)); print('pas',e[14000:-3].min(),e[14000:-3].max())
    G=(q,a,b); pickle.dump((G,None),open('/home/claude/lyon5/axeG.pkl','wb')); print('long',q[-1],'écart 6680:',np.hypot(a[14050]-G0[1][14050],b[14050]-G0[2][14050]))
    AX['G']=G; im=[]
    for a_ in range(14060,int(q[-1]),250) if 'im' in sys.argv else ():
        B=bande('G',a_,min(a_+250,q[-1]-2),-26,26,.13); B=cv2.copyMakeBorder(B,0,0,0,max(0,1924-B.shape[1]),cv2.BORDER_CONSTANT)[:,:1923]
        for k in range(0,250,50): cv2.putText(B,str(a_+k),(int(k/.13),16),0,.6,(0,255,255),2)
        for k in range(5): y=int((26+1.3+3.5*k)/.13); cv2.line(B,(0,y),(1923,y),(0,0,255) if k==0 else (0,160,255),1)
        im+=[B,np.full((4,B.shape[1],3),255,np.uint8)]
    if im: cv2.imwrite('/tmp/b1.jpg',np.vstack(im[:14]));cv2.imwrite('/tmp/b2.jpg',np.vstack(im[14:]))
