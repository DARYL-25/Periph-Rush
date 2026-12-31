# vues.py "col,s,yaw[,l] ..." ncol w h fov : photos au choix (yaw relatif au sens de marche)
import sys; A=sys.argv[1].split(); n=int(sys.argv[2]); w,h,f=int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]); sys.argv=['x']
import json,os,cv2,numpy as np,subprocess,pickle
O=json.load(open('/home/claude/lyon9/pano_s.json')); G=pickle.load(open('/home/claude/lyon9/axeG.pkl','rb'))[0]
src=open('pl.py').read(); exec(src[src.index("PH="):src.index("def cap")])
def cap(s): i=int(np.clip(s,1,len(G[1])-2)); return np.degrees(np.arctan2(G[1][i+1]-G[1][i-1],-(G[2][i+1]-G[2][i-1])))
R=[]
for a in A:
    q=a.split(','); c,s,y=q[0],float(q[1]),float(q[2]); l=float(q[3]) if len(q)>3 else None
    o=min([o for o in O if o['col'].startswith(c) and o['fov']==360],key=lambda o:abs(o['s']-s)+(abs(o['l']-l)*2 if l is not None else abs(o['l'])*.3)); I=img(o)
    if I is None: continue
    v=vue(I,cap(o['s'])-o['az']+y,0,f,w,h).copy(); cv2.putText(v,f"{o['s']:.0f} l{o['l']:.0f} {c} y{y:.0f}",(6,20),0,.6,(0,255,255),2); R.append(v)
while len(R)%n: R.append(R[0]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]),[1,84])
