from bake import *; from ortho import bande
from shapely.geometry import shape
B=json.load(open(D+'bati.json')); L=[]
for f in B:
    g=shape(f['geometry']); p=f['properties']
    for q in(g.geoms if hasattr(g,'geoms') else[g]):
        c=np.array(q.exterior.coords)[:,:2]; x=c[:,0]-X0;z=Y0-c[:,1]; s,l=sl(x,z)
        if s.max()<17950 or s.min()>21050 or np.abs(l).min()>135 or np.abs(l).min()<11 or l.min()*l.max()<0: continue
        L.append(dict(id=f['id'].split('.')[-1],s=s.round(1).tolist(),l=l.round(1).tolist(),h=p.get('hauteur'),z=p.get('altitude_minimale_sol'),nat=p.get('usage_1'),c=np.c_[x,z].tolist()))
L.sort(key=lambda o:min(o['s'])); json.dump(L,open(D+'bati_sl.json','w')); print(len(L))
if __name__=='__main__':
    for i,o in enumerate(L): print(i,'s%.0f-%.0f l%.0f-%.0f h%s'%(min(o['s']),max(o['s']),min(o['l']),max(o['l']),o['h']),end=' | ')
    from ortho import sample
    cv=[]
    for a in range(17900,21100,400):
        r=.2; b=bande('G',a,a+400,-135,175,r,2)
        for i,o in enumerate(L):
            p=np.c_[(np.array(o['s'])-a)/r,(np.array(o['l'])+135)/r].astype(np.int32)
            if p[:,0].max()<0 or p[:,0].min()>400/r: continue
            cv2.polylines(b,[p],True,(0,0,255),2); m=p.mean(0).astype(int); cv2.putText(b,str(i),(int(np.clip(m[0]-18,5,400/r-50)),int(np.clip(m[1],20,310/r-10))),0,.9,(0,255,255),3)
        for k in range(0,400,50): cv2.putText(b,str(a+k),(int(k/r),20),0,.7,(255,255,0),2)
        cv.append(b)
    for k in range(5): cv2.imwrite(f'/tmp/pl{k}.jpg',np.vstack(cv[2*k:2*k+2]),[1,85])
