from planche import *
R=json.load(open(D+'pano_droite.json'))
def rel(o,yaw,pitch=0,fov=95,w=1200,h=800,k='hd'):
    im=get(o,k); from ortho import frame; import pickle
    G,_=pickle.load(open(D+'axeG.pkl','rb')); X,Z,tx,tz=frame(G,np.array([o['s']])); hd=np.degrees(np.arctan2(tx[0],-tz[0]))%360
    v=persp(im,(hd+yaw-(o['az'] or 0)),pitch,fov,w,h); cv2.putText(v,f"s{o['s']:.0f} l{o['l']:.1f} {o['t']} {o['col'][:4]} {im.shape[1]}",(8,28),0,.8,(0,255,255),2); return v
if __name__=='__main__':
    L=[]
    for col,s in(('d2b8453c',620),('b9db09c7',560),('95054095',830),('d2b8453c',1100)):
        c=[o for o in R if o['col'].startswith(col) and 12<o['l']<34]; o=min(c,key=lambda o:abs(o['s']-s)); L.append(rel(o,90,8)); L.append(rel(o,0,0))
    cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(L[i:i+2]) for i in range(0,8,2)]),[1,85])
