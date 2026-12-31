from bake import *; import cv2
H,W=SOL.shape; m=np.zeros((H,W),np.uint8)
for f in json.load(open(D+'eau.json')):
    g=shape(f['geometry'])
    for p in(g.geoms if hasattr(g,'geoms') else[g]):
        r=lambda c: np.array([((q[0]-X0-rx)*2,(Y0-q[1]-rz)*2) for q in c],np.float64).round().astype(np.int32)
        cv2.fillPoly(m,[r(p.exterior.coords)],1)
        for i in p.interiors: cv2.fillPoly(m,[r(i.coords)],0)
np.save(D+'eau.npy',m>0); print(m.mean()); v=SOL[(m>0)]; print('cotes eau',np.nanpercentile(v,[1,10,50,90]))
C=RA['haut'][(m>0)]; print(np.percentile(C[C>-50],[1,5,20,50]))
