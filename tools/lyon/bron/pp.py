# pp.py "s,cap,tang,fov" ... : vues de la collection de mars 2023 (ou C=xxxx)
from pl import *
c=os.environ.get('C','926901ee'); W,H,n=[int(x) for x in os.environ.get('G','620,380,3').split(',')]; P=[o for o in O if o['col'].startswith(c) and o['fov']==360]; R=[]
for a in sys.argv[1:]:
    s,y,p,f=map(float,a.split(',')); o=min(P,key=lambda q:abs(q['s']-s)+abs(q['l']-9)*3); v=vue(img(o,'hd'),(180 if c.startswith('9b223') else 0)+cap(o['s'])-o['az']+y,p,f,W,H).copy(); cv2.putText(v,f"{o['s']:.0f} l{o['l']:.0f} {a}",(6,20),0,.55,(0,0,255),2); R.append(v)
while len(R)%n: R.append(R[0]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]),[1,88])
