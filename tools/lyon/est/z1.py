import pickle,numpy as np
from shapely.geometry import *; from shapely.ops import polygonize,unary_union
import shapely
LN=pickle.load(open('/home/claude/lyon/pcrs_sl.pkl','rb'))
def lignes(s0,s1,l0,l1,ext=.35):
    B=box(s0,l0,s1,l1); L=[]
    for k,q in LN.items():
        if 'mur' in k: continue
        for p in q:
            p=p.copy(); 
            if len(p)<2 or p[:,0].max()<s0 or p[:,0].min()>s1: continue
            if np.hypot(*(p[0]-p[-1]))>.05:
                for a,b in((0,1),(-1,-2)):
                    d=p[a]-p[b]; n=np.hypot(*d); 
                    if n>0: p[a]=p[a]+d/n*ext
            g=LineString(p).intersection(B)
            if not g.is_empty: L.append(g)
    return L,B
def faces(s0,s1,l0,l1,plus=()):
    L,B=lignes(s0,s1,l0,l1); u=unary_union(L+[B.boundary]+[LineString(p) for p in plus]); u=shapely.set_precision(u,.01); return [f for f in polygonize(u)]
if __name__=='__main__':
    import sys,cv2; from ortho import bande; from passe1 import G
    a=float(sys.argv[1]); n=int(sys.argv[2]); w=110; r=.06; F=[f for f in faces(330,2130,11,36.9) if f.area>1.2]; print(len(F)); O=[]
    for k in range(n):
        s0=a+k*w; im=bande('G',s0,s0+w,10,37,r).copy(); ov=im.copy(); rg=np.random.default_rng(3)
        for i,f in enumerate(F):
            c=tuple(int(v) for v in rg.integers(40,255,3)); m=np.round((np.array(f.exterior.coords)-[s0,10])/r).astype(int); cv2.fillPoly(ov,[m],c)
        im=cv2.addWeighted(im,.5,ov,.5,0); O.append(im)
    cv2.imwrite('/tmp/m.jpg',np.vstack(O),[1,80])
