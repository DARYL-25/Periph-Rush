import sys; from zz import *; import quai_def as Q
def f(a,w=150,l0=4,h=58,r=.1):
    b=bande('G',a,a+w,l0,l0+h,r,2); o=b.copy(); k=1/r; T=lambda c:[np.round((np.array(q)-[a,l0])*k).astype(np.int32) for q in c]
    D=Q.DOM; 
    for g in(D.geoms if hasattr(D,'geoms') else [D]): cv2.fillPoly(o,T([g.exterior.coords]+[i.coords for i in g.interiors]),(60,160,60))
    b=cv2.addWeighted(b,.6,o,.4,0)
    for p,wd,a_,b_,c in Q.MRK: cv2.polylines(b,T([p]),False,(0,0,255),1,cv2.LINE_AA)
    for S in Q.SORTIES: cv2.polylines(b,T([S[6]]),False,(255,0,255),2); cv2.polylines(b,T([S[7]]),False,(255,255,0),2)
    for q in range(int(np.ceil(a/50)*50),int(a+w),50): cv2.putText(b,str(q),(int((q-a)*k),14),0,.5,(0,255,255),1)
    return b
A=[float(x) for x in sys.argv[1].split(',')]; n=int(sys.argv[2]); im=[f(a) for a in A]; cv2.imwrite('/tmp/m.jpg',np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)]),[1,85])
