from pl import *
c='9b223da9'; P=[o for o in O if o['col'].startswith(c) and o['fov']==360]; R=[]
for a in sys.argv[1:]:
    s,y,p,f=map(float,a.split(',')); o=min(P,key=lambda q:abs(q['s']-s)); v=vue(img(o,'hd'),180+cap(o['s'])-o['az']+y,p,f,620,420).copy(); cv2.putText(v,a,(6,20),0,.6,(0,0,255),2); R.append(v)
while len(R)%3: R.append(R[0]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(R[i:i+3]) for i in range(0,len(R),3)]),[1,88])
