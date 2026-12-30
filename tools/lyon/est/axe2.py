# axe du jeu prolongé : marquage gauche de la chaussée sud - 1,3 m ; raccord à l'ancien axe à s = 3290
from lignes import *; import sys; import pickle
from scipy.ndimage import median_filter,gaussian_filter1d
PR=[(560,-5.6),(700,-5.6),(950,-6.3),(1015,-6.2),(1055,-3.2),(1070,-2.4),(1085,-2.8),(1110,-2.6),(1130,-3.9),(1150,-6),(1175,-6.4),(1200,-5.3),(1250,-3.9),(1330,-3.8),(1360,-4.1),(1440,-3.9),(1480,-4.5),(1550,-4.5),(1600,-4.2),(1650,-4.8),(1680,-6.6),(1700,-8.0),(1730,-9.0),(1760,-7.6),(1780,-5.8),(1800,-4.7),(1850,-4.4),(1950,-4.7),(2100,-5.1),(2190,-5.6),(2200,-4.6),(2250,-3.7),(2300,-2.6),(2440,-2.7),(2450,-3.8),(2600,-3.6),(2680,-4.6),(2700,-4.5),(2940,-4.3),(3190,-4.6),(3440,-4.5),(3450,-5.2),(3600,-5.3),(3640,-5.0),(3690,-4.3),(3760,-4.6),(3800,-4.2),(3900,-5),(3950,-5.4),(4000,-5.1),(4100,-6.2),(4200,-7.85),(4300,-8.1),(4400,-7.2),(4500,-5.9),(4600,-5)]
LIBRE=[(1005,1062),(1652,1798),(3605,3690)]   # changements de file : tracé imposé
if __name__=='__main__':
    s,l,r=ligne('S',560,4600,PR,1.1); print('réponse',np.percentile(r,[5,25,50]))
    pr=np.interp(s,*np.array(PR).T); l=median_filter(l,25,mode='nearest')
    for a_,b_ in LIBRE: k=(s>=a_)&(s<=b_); l[k]=pr[k]
    l=gaussian_filter1d(l,7,mode='nearest')-1.3
    X,Z,tx,tz=frame('S',s); x=X-tz*l; z=Z+tx*l
    G0,_=pickle.load(open('/home/claude/lyon2/axeG.pkl','rb')); K=6700; i=np.hypot(x-G0[1][K],z-G0[2][K]).argmin(); print('écart au raccord',np.hypot(x-G0[1][K],z-G0[2][K]).min()); i+=4
    x=np.r_[G0[1][K-1],x[i:]];z=np.r_[G0[2][K-1],z[i:]]; d=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(z)))]
    t=np.arange(1,d[-1]); a=np.r_[G0[1][:K],np.interp(t,d,x)];b=np.r_[G0[2][:K],np.interp(t,d,z)]; q=np.arange(len(a)).astype(float); a5=gaussian_filter1d(a,5,mode='nearest');b5=gaussian_filter1d(b,5,mode='nearest'); w=np.clip((q-6675)/15,0,1); a=a*(1-w)+a5*w;b=b*(1-w)+b5*w; e=np.hypot(np.diff(a),np.diff(b)); print('pas',e[6600:-3].min(),e[6600:-3].max())
    G=(q,a,b); pickle.dump((G,None),open('/home/claude/lyon3/axeG.pkl','wb')); print('long',q[-1],'écart 6680:',np.hypot(a[6680]-G0[1][6680],b[6680]-G0[2][6680]))
    AX['G']=G; im=[]
    for a_ in range(6700,int(q[-1]),250) if 'im' in sys.argv else ():
        B=bande('G',a_,min(a_+250,q[-1]-2),-26,26,.13); B=cv2.copyMakeBorder(B,0,0,0,max(0,1924-B.shape[1]),cv2.BORDER_CONSTANT)[:,:1923]
        for k in range(0,250,50): cv2.putText(B,str(a_+k),(int(k/.13),16),0,.6,(0,255,255),2)
        for k in range(5): y=int((26+1.3+3.5*k)/.13); cv2.line(B,(0,y),(1923,y),(0,0,255) if k==0 else (0,160,255),1)
        im+=[B,np.full((4,B.shape[1],3),255,np.uint8)]
    if im: cv2.imwrite('/tmp/b1.jpg',np.vstack(im[:14]));cv2.imwrite('/tmp/b2.jpg',np.vstack(im[14:]))
