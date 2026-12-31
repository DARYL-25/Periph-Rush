# pf.py col s,s,.. w ncol [lat] : photos à plat, mosaïque
import sys; from pl import *
c=sys.argv[1]; w=int(sys.argv[3]); n=int(sys.argv[4]); lt=float(sys.argv[5]) if len(sys.argv)>5 else 6; P=[o for o in O if o['col'].startswith(c) and abs(o['l']-lt)<9]; R=[]
from concurrent.futures import ThreadPoolExecutor
S=[min(P,key=lambda q:abs(q['s']-float(s))+(0 if abs((q['az'] or 0)-cap(q['s'])+180)%360-180<60 else 0)) for s in sys.argv[2].split(',')]
with ThreadPoolExecutor(6) as ex: list(ex.map(img,S))
for o in S:
    I=img(o); h,W=I.shape[:2]; v=cv2.resize(I,(w,int(h*w/W)),interpolation=cv2.INTER_AREA); cv2.putText(v,f"{o['s']:.0f} l{o['l']:.0f}",(6,22),0,.7,(0,0,0),4); cv2.putText(v,f"{o['s']:.0f} l{o['l']:.0f}",(6,22),0,.7,(0,255,255),2); R.append(v)
h=min(r.shape[0] for r in R); R=[r[:h] for r in R]
while len(R)%n: R.append(R[0]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]),[1,86]); print(R[0].shape)
