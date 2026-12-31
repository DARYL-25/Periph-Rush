# vues photo : "s:l:rel:pitch:fov[:col]" ; rel = cap par rapport à l'axe (0 devant, 90 droite)
import sys,json,os,subprocess,cv2,numpy as np,pickle
sys.path.insert(0,'/home/claude/lynord')
D='/home/claude/lyon7/'; O=[o for o in json.load(open(D+'pano_s.json')) if o['fov']==360]; G=pickle.load(open(D+'axeG.pkl','rb'))[0]
os.makedirs(D+'ph',exist_ok=True)
def get(o,q='hd'):
    f=D+f"ph/{o['id']}.jpg"
    if not os.path.exists(f): subprocess.run(['curl','-s','-f','-L','--retry','5','--retry-all-errors','-m','120','-o',f,o[q]])
    return cv2.imread(f)
def persp(im,yaw,pitch,fov,w,h):
    H,W=im.shape[:2]; f=w/2/np.tan(np.radians(fov/2)); x,y=np.meshgrid(np.arange(w)-w/2+.5,np.arange(h)-h/2+.5); d=np.stack([x/f,-y/f,np.ones_like(x)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); p=np.radians(pitch)
    Y=d[...,1]*np.cos(p)+d[...,2]*np.sin(p); Z=-d[...,1]*np.sin(p)+d[...,2]*np.cos(p); lon=np.arctan2(d[...,0],Z)+np.radians(yaw); lat=np.arcsin(np.clip(Y,-1,1)); return cv2.remap(im,((lon/(2*np.pi)+.5)%1*W).astype(np.float32),((.5-lat/np.pi)*H).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def cap(s): i=int(np.clip(s,2,len(G[0])-3)); return np.degrees(np.arctan2(G[1][i+2]-G[1][i-2],-(G[2][i+2]-G[2][i-2])))
def vue(a,w=950,h=560):
    q=a.split(':'); s,l,rel,pi,fo=map(float,q[:5]); C=[o for o in O if abs(o['s']-s)<40 and (len(q)<6 or o['col'].startswith(q[5]))]
    if not C: print('rien',a); return np.zeros((h,w,3),np.uint8)
    o=min(C,key=lambda o:abs(o['s']-s)*.6+abs(o['l']-l)); im=get(o)
    if im is None: print('KO'); return np.zeros((h,w,3),np.uint8)
    v=persp(im,cap(o['s'])+rel-(o['az'] or 0),pi,fo,w,h); cv2.putText(v,f"s{o['s']:.0f} l{o['l']:.0f} {o['t'][:7]} {o['col'][:4]} rel{rel:.0f}",(8,24),0,.75,(0,255,255),2); return v
if __name__=='__main__':
    V=[vue(a) for a in sys.argv[1].split(',')]
    if len(V)%2: V.append(V[0]*0)
    cv2.imwrite(sys.argv[2] if len(sys.argv)>2 else '/tmp/m.jpg',np.vstack([np.hstack(V[k:k+2]) for k in range(0,len(V),2)]),[1,84])
