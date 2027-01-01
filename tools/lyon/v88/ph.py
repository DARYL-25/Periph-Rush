# ph.py s0 s1 pas [out] : photos Panoramax (regard seulement) dans le sens de la marche
import sys,json,numpy as np,subprocess,cv2,math
from pyproj import Transformer
from concurrent.futures import ThreadPoolExecutor
A=np.array(json.load(open('/home/claude/l88/ax.json'))); I=Transformer.from_crs(2154,4326,always_xy=True); F=Transformer.from_crs(4326,2154,always_xy=True)
s0,s1,st=map(float,sys.argv[1:4]); seen={}
def q(s):
    x,z=A[int(s/5)%len(A),:2]; X,Y=x+841700,6516900-z; a=I.transform(X-45,Y-45); b=I.transform(X+45,Y+45)
    r=subprocess.run(['curl','-s','-m','50',f'https://api.panoramax.xyz/api/search?bbox={a[0]:.6f},{a[1]:.6f},{b[0]:.6f},{b[1]:.6f}&limit=400'],capture_output=True).stdout
    try: return json.loads(r).get('features',[])
    except Exception: return []
with ThreadPoolExecutor(6) as ex:
    for L in ex.map(q,np.arange(s0,s1,60)):
        for f in L: seen[f['id']]=f
O=[]
for f in seen.values():
    x,y=F.transform(*f['geometry']['coordinates']); x-=841700; z=6516900-y; d=np.hypot(A[:,0]-x,A[:,1]-z); i=d.argmin()
    lat=(x-A[i,0])*-A[i,4]+(z-A[i,1])*A[i,3]; p=f['properties']; az=p.get('view:azimuth'); fov=(p.get('pers:interior_orientation') or {}).get('field_of_view')
    if d[i]>22 or az is None: continue
    h=math.degrees(math.atan2(A[i,3],-A[i,4]))%360; da=(az-h+180)%360-180
    if fov!=360 and abs(da)>50: continue
    O.append((i*5+((x-A[i,0])*A[i,3]+(z-A[i,1])*A[i,4]),lat,da,fov,p['datetime'][:10],f['assets']['sd']['href'],f['assets']['hd']['href']))
O.sort(); print(len(seen),len(O)); import collections; print(collections.Counter((o[4][:7],o[3]) for o in O))
S=[]
for s in np.arange(s0,s1,st):
    c=[o for o in O if abs(o[0]-s)<st/2+6 and -3<o[1]<25]
    if c: S.append(max(c,key=lambda o:(o[3]==360,o[4]>='2026-02',-abs(o[1]-5)//6,-abs(o[0]-s))))
def g(o):
    for _ in range(4):
        b=subprocess.run(['curl','-s','-m','60','-L',o[5]],capture_output=True).stdout
        if len(b)>5000: break
    else: return None
    i=cv2.imdecode(np.frombuffer(b,np.uint8),1)
    if i is None: return None
    if o[3]==360:
        H,W=i.shape[:2]; c=int(W/2-(o[2]+(180 if o[4]=='2026-08-18' else 0))/360*W)%W; i=np.roll(i,W//2-c,1)[int(H*.3):int(H*.62),int(W*.36):int(W*.64)]
    i=cv2.resize(i,(620,int(620*i.shape[0]/i.shape[1])))[:420]; i=cv2.copyMakeBorder(i,0,420-i.shape[0],0,0,0); cv2.putText(i,'%d %s'%(o[0],o[4]),(8,26),0,.8,(0,0,255),2); return i
with ThreadPoolExecutor(3) as ex: M=[i for i in ex.map(g,S) if i is not None]
while len(M)%4: M.append(M[0]*0)
cv2.imwrite(sys.argv[4] if len(sys.argv)>4 else '/tmp/ph.jpg',np.vstack([np.hstack(M[k:k+4]) for k in range(0,len(M),4)]),[1,82])
