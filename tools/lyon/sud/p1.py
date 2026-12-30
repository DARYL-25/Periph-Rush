from planche import *
from collections import defaultdict
C=defaultdict(list)
for o in O:
    if o['N'][1]<7 and o['N'][0]<4400: C[o['col']].append(o)
for c,l in sorted(C.items(),key=lambda q:-len(q[1]))[:14]: print(c[:8],l[0]['t'],l[0]['lic'],l[0]['fov'],len(l),round(min(o['N'][0] for o in l)),round(max(o['N'][0] for o in l)),round(np.median([((o['az'] or 0)-o['N'][2]+180)%360-180 for o in l])))
A=pick('S',2300,3400,95,['ac305aa9']);fetch(A);sheet([view(o,'S') for o in A],'/tmp/p1.jpg')
B=pick('S',3000,6400,230,['62bb2cd3']);fetch(B);sheet([view(o,'S') for o in B],'/tmp/p2.jpg')
