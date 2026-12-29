from fac5 import *
Q=[o for o in liste() if o['col'][:4]=='9505']; print([(i,round(o['s']),round(o['l'])) for i,o in enumerate(Q)])
def c1(o,y=(-16,9,0),ds=-4,l=19):
    c=cam0(o); X,Z,tx,tz=frame(G,np.array([o['s']+ds])); c[0]=X[0]-tz[0]*l;c[2]=Z[0]+tx[0]*l; c[3:]+=np.radians(y); return c
def montre(im,s0,res):
    im=im.copy(); H,W=im.shape[:2]
    for k in range(0,int(W*res)+1,5): cv2.line(im,(int(k/res),0),(int(k/res),H),(0,255,255) if (s0+k)%10==0 else (90,90,90),1); cv2.putText(im,str(int(s0+k)),(int(k/res)+2,12),0,.45,(0,255,255),1)
    for k in range(0,int(H*res),5): y=int(H-(k+.3)/res); cv2.line(im,(0,y),(W,y),(255,255,0) if k%10==0 else (90,90,90),1)
    return im
if __name__=='__main__':
    ids=[int(x) for x in sys.argv[1].split(',')]; L=[]
    for i in ids: o=Q[i]; a=round((o['s']-24)/5)*5; L.append(montre(rect(get(o,'hd'),c1(o),a,a+50,34,.05),a,.05)); cv2.putText(L[-1],'#%d s%.0f'%(i,o['s']),(10,40),0,1,(0,0,255),2)
    if len(L)%2: L.append(L[0]*0)
    cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(L[k:k+2]) for k in range(0,len(L),2)]),[1,85])
