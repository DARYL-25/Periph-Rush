# pl.py col s,s,s... cap:fov;cap:fov w h -> /tmp/m.jpg  (cap relatif au sens de marche, + à droite ; tangage optionnel cap:fov:tangage)
import sys,json,os,cv2,numpy as np,subprocess
from bake import D,G,frame
O=json.load(open(D+'pano_s.json')); PH='/home/claude/lyon7/ph/'
def img(o,k='sd'):
    f=PH+o['id']+('' if k=='sd' else '_hd')+'.jpg'
    if not os.path.exists(f) or os.path.getsize(f)<5000: subprocess.run(['curl','-s','-f','-L','--retry','5','--retry-all-errors','-m','90','-o',f,o[k]])
    return cv2.imread(f)
def vue(I,yaw,pit,fov,w,h):
    H,W=I.shape[:2]; f=w/2/np.tan(np.radians(fov)/2); x,y=np.meshgrid(np.arange(w)-w/2,np.arange(h)-h/2); d=np.stack([x/f,-y/f,np.ones_like(x,float)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); p=np.radians(pit); Y=d[...,1]*np.cos(p)+d[...,2]*np.sin(p); Z=-d[...,1]*np.sin(p)+d[...,2]*np.cos(p); X=d[...,0]; a=np.arctan2(X,Z)+np.radians(yaw); e=np.arcsin(np.clip(Y,-1,1))
    return cv2.remap(I,(((a/(2*np.pi)+.5)%1)*W).astype(np.float32),((.5-e/np.pi)*H).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def cap(s): X,Z,tx,tz=[float(v[0]) for v in frame(G,np.array([s]))]; return np.degrees(np.arctan2(tx,-tz))
if __name__=='__main__':
    c=sys.argv[1]; V=[tuple(map(float,(q+':0').split(':')[:3])) for q in sys.argv[3].split(';')]; w,h=int(sys.argv[4]),int(sys.argv[5]); k=sys.argv[6] if len(sys.argv)>6 else 'sd'; R=[]
    P=[o for o in O if o['col'].startswith(c) and o['fov']==360]
    for s in map(float,sys.argv[2].split(',')):
        o=min(P,key=lambda q:abs(q['s']-s)); I=img(o,k); L=[]
        for y,f,p in V:
            v=vue(I,(180 if c.startswith('9b223') else 0)+cap(o['s'])-o['az']+y,p,f,w,h).copy(); cv2.putText(v,f"{o['s']:.0f} l{o['l']:.0f}",(6,20),0,.6,(0,255,255),2); L.append(v)
        R.append(np.hstack(L))
    n=max(1,int(sys.argv[7])) if len(sys.argv)>7 else 1; R=[np.hstack(R[i:i+n]) for i in range(0,len(R)//n*n,n)]; cv2.imwrite('/tmp/m.jpg',np.vstack(R),[1,88])
