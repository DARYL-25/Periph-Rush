from planche import *
import sys
def near(ax,s,back,cols=None,n=1,dmax=9,fov=None):
    c=[o for o in O if 8<s-o[ax][0]<back and o[ax][1]<dmax and (cols is None or o['col'][:8] in cols)and(fov is None or o['fov']==fov)]
    return sorted(c,key=lambda o:abs(s-o[ax][0]-back*.5))[:n]
if __name__=="__main__":
    g0=2850
    L=[]
    for g in (742,795,1302,1464,1614,2160): L+=[('S',o) for o in near('S',g+g0,75,['62bb2cd3','5ffbc295','1d28d929'])]
    fetch([o for _,o in L],'hd'); 
    im=[]
    for ax,o in L:
        a=get(o,'hd'); print(o['id'],a.shape,o['S'][0]-g0,o['t']); h,w=a.shape[:2]; a=a[int(h*.05):int(h*.72)]; a=cv2.resize(a,(960,int(960*a.shape[0]/w))); cv2.putText(a,f"g{o['S'][0]-g0:.0f} {o['t']}",(8,24),0,.8,(0,255,255),2); im.append(a[:430] if a.shape[0]>=430 else cv2.copyMakeBorder(a,0,430-a.shape[0],0,0,0))
    if len(im)%2: im.append(im[0]*0)
    cv2.imwrite('/tmp/p1.jpg',np.vstack([np.hstack(im[i:i+2]) for i in range(0,len(im),2)]))
