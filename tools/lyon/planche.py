import json,subprocess,sys,numpy as np,cv2,os
from concurrent.futures import ThreadPoolExecutor
D='/home/claude/lyon/'
O=json.load(open(D+'pano_s.json'))
def get(o,k='sd'):
    f=D+'ph/'+o['id']+'_'+k+'.jpg'
    if not os.path.exists(f) or os.path.getsize(f)<5000: subprocess.run(['curl','-s','-f','-L','--retry','5','--retry-all-errors','-m','90','-o',f,o[k]])
    return cv2.imread(f)
def persp(im,yaw,pitch=0,fov=85,w=640,h=400):
    H,W=im.shape[:2];f=w/2/np.tan(np.radians(fov/2))
    x,y=np.meshgrid(np.arange(w)-w/2,np.arange(h)-h/2); z=np.full_like(x,f,dtype=float)
    p=np.radians(pitch); y2=y*np.cos(p)-z*np.sin(p); z2=y*np.sin(p)+z*np.cos(p)
    lon=np.arctan2(x,z2)+np.radians(yaw); lat=np.arctan2(y2,np.hypot(x,z2))
    return cv2.remap(im,(((lon/(2*np.pi)+.5)%1)*W).astype(np.float32),((lat/np.pi+.5)*H).clip(0,H-1).astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def view(o,ax,rel=0,**k):
    im=get(o,k.pop('res','sd'))
    if im is None: return np.zeros((400,640,3),np.uint8)
    if o['fov']==360:
        v=persp(im,(o[ax][2]+rel-(o['az'] or 0)),**k)
    else:
        h=int(640*im.shape[0]/im.shape[1]); v=cv2.resize(im,(640,h),interpolation=cv2.INTER_AREA)[max(0,(h-400)//2):][:400]
        if v.shape[0]<400: v=cv2.copyMakeBorder(v,0,400-v.shape[0],0,0,cv2.BORDER_CONSTANT)
    cv2.putText(v,f"{ax}{o[ax][0]:.0f} {o['t']} {o['col'][:4]}",(8,22),0,.6,(0,255,255),2); return v
def sheet(L,out,cols=3):
    while len(L)%cols: L.append(np.zeros_like(L[0]))
    cv2.imwrite(out,np.vstack([np.hstack(L[i:i+cols]) for i in range(0,len(L),cols)]),[1,82])
def pick(ax,a,b,step,cols=None,dmax=8,fov=None):
    C=[o for o in O if a<=o[ax][0]<=b and o[ax][1]<dmax and (cols is None or o['col'][:8] in cols) and(fov is None or o['fov']==fov)]
    r=[]
    for s in np.arange(a,b+1,step):
        c=[o for o in C if abs(o[ax][0]-s)<step*.6]
        if c:
            b_=min(c,key=lambda o:abs(o[ax][0]-s)); 
            if b_ not in r: r.append(b_)
    return r
def fetch(L,k='sd'):
    with ThreadPoolExecutor(6) as ex: list(ex.map(lambda o:get(o,k),L))
