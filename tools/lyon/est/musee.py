from passe2 import *; from shapely.geometry import Point
from shapely.ops import unary_union
def pt2(s,l): X,Z,tx,tz=frame(G,np.array([float(s)])); return X[0]-tz[0]*l,Z[0]+tx[0]*l
c0=pt2(2060,-55); B=[b for b in BAT if b.is_valid and b.distance(Point(*c0))<70 and b.area>1500]; print([(round(b.area),round(b.distance(Point(*c0)))) for b in B]); Zm=unary_union(B).convex_hull.buffer(7)
import pickle as pk; pk.dump(Zm,open(D+'musee.pkl','wb')); x0,z0,x1,z1=Zm.bounds; print(Zm.bounds,Zm.area)
if __name__=='__main__':
    BB=bornes(); F=[f for f,l,d in PARTS if l==3 and BB[f][0]<x1 and BB[f][2]>x0 and BB[f][1]<z1 and BB[f][3]>z0]; print(len(F)); M=Mesh()
    for f in F:
        for q in load(f):
            v=q['v']; v[:,1]-=H0+GEO; c=v[q['i']].mean(1); s,l=sl(c[:,0],c[:,2]); i=np.clip(s.astype(int),0,3300); h=c[:,1]-sol(c[:,0],c[:,2]); M.add(q,contains_xy(Zm,c[:,0],c[:,2])&(c[:,1]>1.2)&(h>.5)&(l<T['NO'][i]-3))
    M.fin(); print(len(M.i)); v,i=simplifie(M.v,M.i,110000,3); i,_=propre(v,i); sc=o3d.t.geometry.RaycastingScene(nthreads=2); sc.add_triangles(o3d.core.Tensor(v.astype(np.float32)),o3d.core.Tensor(i.astype(np.uint32)))
    b=visib(sc,v,i,1950,2350,av=900,ap=60,pas=20); k=np.isfinite(b)
    for _ in range(2): vv=np.zeros(len(v),bool); vv[i[k]]=True; k|=vv[i].any(1)     # marge : pas de trous
    i=i[k]; print('vus',len(i)); v,i=simplifie(v,i,46000,7); ech=np.ones(len(i)); vo,ut,ii,W,H=cuit2(M,v,i,ech,2048,11); im=adoucir(texture(M,v,vo,ut,ii,W,H)); ecrire(OUT+'fmusee.bin',v[vo],normales(v,i)[vo],ut/[W,H],ii); cv2.imwrite(OUT+'fmusee.png',im); print(len(ii),im.shape)
