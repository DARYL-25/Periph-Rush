from fac2 import *
def test(col,sc,w=24,y1=28):
    s0,s1=sc-w,sc+w; A,_=ref(s0,s1,y1,.05); c=[o for o in R if o['col'].startswith(col) and 14<o['l']<32]; c=sorted(c,key=lambda o:abs(o['s']-sc))[:2]; L=[A]
    for o in c: print(o['s'],o['l'],o['az'],get(o,'hd').shape); L.append(rect(get(o,'hd'),cam0(o),s0,s1,y1,.05))
    return np.vstack(L)
cv2.imwrite('/tmp/m.jpg',np.hstack([test('b9db',720),test('d2b8',1100)]),[1,85])
