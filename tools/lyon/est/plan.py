from bake import *; from ortho import bande
from shapely.geometry import shape
B=json.load(open(D+'bati.json')); L=[]
for f in B:
    g=shape(f['geometry']); p=f['properties']
    for q in(g.geoms if hasattr(g,'geoms') else[g]):
        c=np.array(q.exterior.coords)[:,:2]; x=c[:,0]-X0;z=Y0-c[:,1]; s,l=sl(x,z)
        if s.max()<6720 or s.min()>10800 or l.max()<11 or l.min()>95 or (l<0).any(): continue
        L.append(dict(id=f['id'].split('.')[-1],s=s.round(1).tolist(),l=l.round(1).tolist(),h=p.get('hauteur'),z=p.get('altitude_minimale_sol'),nat=p.get('usage_1'),c=np.c_[x,z].tolist()))
L.sort(key=lambda o:min(o['s'])); json.dump(L,open(D+'bati_sl.json','w')); print(len(L))
if __name__=='__main__':
    for i,o in enumerate(L): print(i,'s%.0f-%.0f l%.0f-%.0f h%s'%(min(o['s']),max(o['s']),min(o['l']),max(o['l']),o['h']),end=' | ')
    im=[]
    for a in range(3300,4800,150):
        b=bande('G',a,a+150,8,72,.1)
        for i,o in enumerate(L):
            p=np.c_[(np.array(o['s'])-a)/.1,(np.array(o['l'])-8)/.1].astype(np.int32)
            if p[:,0].max()<0 or p[:,0].min()>1500: continue
            cv2.polylines(b,[p],True,(0,0,255),2); m=p.mean(0).astype(int); cv2.putText(b,str(i),(int(np.clip(m[0],5,1450)),int(np.clip(m[1],20,630))),0,.9,(0,255,255),3)
        for k in range(0,150,25): cv2.putText(b,str(a+k),(k*10,18),0,.6,(255,255,0),2)
        im.append(cv2.copyMakeBorder(b,0,4,0,4,cv2.BORDER_CONSTANT,value=(255,255,255)))
    n=[np.hstack(im[k:k+2]) for k in range(0,len(im),2)]; cv2.imwrite('/tmp/m.jpg',cv2.resize(np.vstack(n),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA))
