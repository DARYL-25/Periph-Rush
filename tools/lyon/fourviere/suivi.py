# suivi.py s0 s1 pas ncol [yaw] [w h fov] : photos 360 prises sur notre chaussée, une tous les « pas » mètres
import sys; A=[float(v) for v in sys.argv[1:]]; s0,s1,pas,n=A[0],A[1],A[2],int(A[3]); yaw=A[4] if len(A)>4 else 0; w,h,f=(int(A[5]),int(A[6]),A[7]) if len(A)>5 else (590,330,80)
sys.argv=['x','x','0','75','0','590','300','2']
import json,os,cv2,numpy as np,subprocess,pickle
from concurrent.futures import ThreadPoolExecutor
O=json.load(open('/home/claude/lyon9/pano_s.json')); G=pickle.load(open('/home/claude/lyon9/axeG.pkl','rb'))[0]
src=open('pl.py').read(); exec(src[src.index("PH="):src.index("def cap")]); os.makedirs(PH,exist_ok=True)
def cap(s): i=int(np.clip(s,1,len(G[1])-2)); return np.degrees(np.arctan2(G[1][i+1]-G[1][i-1],-(G[2][i+1]-G[2][i-1])))
P=[o for o in O if o['fov']==360 and -5<o['l']<10 and 'openstreetmap' not in o['sd']]; L=[]
for s in np.arange(s0,s1,pas):
    c=[o for o in P if abs(o['s']-s)<pas/2]
    if c: L.append(min(c,key=lambda o:abs(o['l']-3)*2+abs(o['s']-s)*.3-(4 if o['t']>'2021' else 0)-(8 if 'ign' in o['sd'] else 0)))
with ThreadPoolExecutor(6) as ex: J=list(ex.map(img,L))
R=[]
for o,I in zip(L,J):
    if I is None: continue
    v=vue(I,cap(o['s'])-o['az']+yaw,0,f,w,h).copy(); cv2.putText(v,f"{o['s']:.0f} l{o['l']:.0f} {o['col'][:4]} {o['t'][2:7]}",(6,20),0,.6,(0,255,255),2); R.append(v)
while len(R)%n: R.append(R[0]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]),[1,84])
