from q2 import *
c=sorted([o for o in R if o['col'].startswith('95054095') and 10<o['l']<36],key=lambda o:o['s']); print(len(c),[(round(o['s']),round(o['l'])) for o in c][::6])
L=[]
for s in range(1060,1880,100):
    o=min(c,key=lambda o:abs(o['s']-s)); L.append(rel(o,20,0,100,900,560)); L.append(rel(o,90,8,100,900,560))
L=L[:18]; 
while len(L)%4: L.append(L[0]*0)
cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(L[i:i+4]) for i in range(0,len(L),4)]),[1,82])
