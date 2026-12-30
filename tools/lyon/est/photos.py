import json,numpy as np,subprocess,os,sys,math
from axe import S,N
from concurrent.futures import ThreadPoolExecutor
O=json.load(open('/home/claude/lyon/pano_route.json'))
def proj(P,d,x,y):
    a=P[:-1,:2];b=P[1:,:2];v=b-a;t=np.clip(((x-a[:,0])*v[:,0]+(y-a[:,1])*v[:,1])/(v**2).sum(1).clip(1e-9),0,1);q=a+v*t[:,None];r=np.hypot(q[:,0]-x,q[:,1]-y);i=r.argmin()
    return d[i]+t[i]*math.hypot(*v[i]),r[i],math.degrees(math.atan2(v[i][0],v[i][1]))%360
for o in O:
    for k,(P,d,_) in(('S',S),('N',N)): o[k]=proj(P,d,o['x'],o['y'])
json.dump(O,open('/home/claude/lyon/pano_s.json','w'))
if __name__=='__main__':
    from collections import Counter,defaultdict
    C=defaultdict(list)
    for o in O:
        if o['S'][1]<7 and o['S'][0]>2300: C[o['col']].append(o)
    for c,l in sorted(C.items(),key=lambda q:-len(q[1]))[:25]: print(c[:8],l[0]['t'],l[0]['lic'],l[0]['fov'],len(l),round(min(o['S'][0] for o in l)),round(max(o['S'][0] for o in l)),'az-err',round(np.median([((o['az'] or 0)-o['S'][2]+180)%360-180 for o in l])))
