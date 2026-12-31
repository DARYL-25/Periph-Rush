# profil en long de la chaussée (axe G) lu sur le maillage 3D, calage geoide avec le LiDAR
from telech import *; from ortho import AX,frame; import pickle,open3d as o3d
G,_=pickle.load(open('/home/claude/lyon7/axeG.pkl','rb'))
def scene(U,keep=None):
    sc=o3d.t.geometry.RaycastingScene(nthreads=2); 
    for u in U:
        for q in load(u): sc.add_triangles(o3d.core.Tensor(q['v'].astype(np.float32)),o3d.core.Tensor(q['i']))
    return sc
if __name__=='__main__':
    P=np.c_[G[1],G[1]*0,G[2]]; U=[]
    parts_=json.load(open('/home/claude/lyon7/parts.json')); 
    # tuiles touchant la chaussée
    bb={}
    U=[u for u,l,D in parts_ if D<20 and l==3]; print(len(U)); sc=scene(U)
    s=G[0]; out={}
    for lat in(-10,-6,-3,3,6,10,13,-13,17,-17,20,23,26):
        X,Z,tx,tz=frame(G,s); x=X-tz*lat;z=Z+tx*lat
        r=np.c_[x,np.full_like(x,400),z,x*0,x*0-1,x*0].astype(np.float32); t=sc.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy(); out[lat]=400-t
    d=np.load('/home/claude/lyon7/raster.npz'); g=d['sol']
    X,Z,tx,tz=frame(G,s); i=((X-tz*5-d['x0'])*2).astype(int); j=((Z+tx*5-d['z0'])*2).astype(int); i=np.clip(i,0,g.shape[1]-1);j=np.clip(j,0,g.shape[0]-1);sol=g[j,i]; df=(out[6]-sol)[20950:24400]; print('ecart mesh-lidar',np.nanpercentile(df,[10,50,90]))
    np.savez('/home/claude/lyon7/profils.npz',s=s,sol=sol,**{f'l{k}':v for k,v in out.items()})
