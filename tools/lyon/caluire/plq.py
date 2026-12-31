# planche de photos sans dépendre du relief : plq.py "col:s,s,…;col:…" yaw fov pitch w h n
import sys,json,os,cv2,numpy as np,subprocess,pickle
O=json.load(open('/home/claude/lyon8/pano_s.json')); G=pickle.load(open('/home/claude/lyon8/axeG.pkl','rb'))[0]
src=open('pl.py').read(); src=src[src.index("PH="):src.index("def cap")]; exec(src)
def cap(s): i=int(np.clip(s,1,len(G[1])-2)); return np.degrees(np.arctan2(G[1][i+1]-G[1][i-1],-(G[2][i+1]-G[2][i-1])))
y,f,p,w,h,n=[float(v) for v in sys.argv[2:8]]; w,h,n=int(w),int(h),int(n); L=[]
for b in sys.argv[1].split(';'):
    c,q=b.split(':'); P=[o for o in O if o['col'].startswith(c) and o['fov']==360 and abs(o['l'])<30 and os.path.exists(PH+o['id']+'.jpg')]
    for s in map(float,q.split(',')):
        o=min(P,key=lambda q:abs(q['s']-s)); I=img(o,sys.argv[8] if len(sys.argv)>8 else 'sd')
        if I is None: continue
        v=vue(I,cap(o['s'])-o['az']+y,p,f,w,h).copy(); cv2.putText(v,f"{o['s']:.0f} l{o['l']:.0f} {c[:4]}",(6,20),0,.6,(0,255,255),2); L.append(v)
while len(L)%n: L.append(L[0]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(L[i:i+n]) for i in range(0,len(L),n)]),[1,86])
