# Cuisson d'un tronçon : tri des triangles du photomaillage, simplification, dépliage, texture recuite
import numpy as np,json,cv2,pickle,sys,os,time
import open3d as o3d,xatlas,fast_simplification
from shapely.geometry import shape,Polygon,box as sbox
from shapely.ops import unary_union
from shapely import contains_xy
from tuile import load; from ortho import AX,frame
D='/home/claude/lyon5/'; X0,Y0,H0=841700.,6516900.,165.; GEO=float(os.environ.get('GEO',49.42))
G,_=pickle.load(open(D+'axeG.pkl','rb')); PARTS=json.load(open(D+'parts.json'))
AX['G']=G
RA=np.load(D+'raster.npz'); SOL=RA['sol'];VEG=RA['veg'];rx,rz=float(RA['x0']),float(RA['z0'])
import scipy.ndimage as nd
_f=D+'solplein.npy'
if not os.path.exists(_f):
    idx=nd.distance_transform_edt(np.isnan(SOL),return_distances=False,return_indices=True); np.save(_f,SOL[tuple(idx)])
SP=np.load(_f)
_c=D+'recal.npy'   # le photomaillage est 0,28 m sous le LiDAR ici : le terrain est ramené à la cote de la chaussée
if not os.path.exists(_c):
    from scipy.spatial import cKDTree as _K
    a_=np.arange(0,SP.shape[1]+20,20);b_=np.arange(0,SP.shape[0]+20,20); A_,B_=np.meshgrid(a_/2+rx,b_/2+rz); k_=np.arange(0,len(G[0]),10); q_=k_[_K(np.c_[G[1][k_],G[2][k_]]).query(np.c_[A_.ravel(),B_.ravel()],workers=2)[1]].reshape(A_.shape); w_=np.clip((q_-14110)/140,0,1); np.save(_c,(.27*w_*w_*(3-2*w_)).astype(np.float32))
_r=np.load(_c); SP=(SP-cv2.resize(_r,(_r.shape[1]*20,_r.shape[0]*20),interpolation=cv2.INTER_LINEAR)[:SP.shape[0],:SP.shape[1]]).astype(np.float32)
def sol(x,z): i=np.clip(((x-rx)*2).astype(int),0,SP.shape[1]-1);j=np.clip(((z-rz)*2).astype(int),0,SP.shape[0]-1);return SP[j,i]
def veg(x,z): i=np.clip(((x-rx)*2).astype(int),0,SP.shape[1]-1);j=np.clip(((z-rz)*2).astype(int),0,SP.shape[0]-1);return VEG[j,i]
def sl(x,z):  # abscisse s et latéral sur l'axe G (plus proche)
    from scipy.spatial import cKDTree
    global KT
    try: KT
    except NameError: KT=cKDTree(np.c_[G[1],G[2]])
    d,i=KT.query(np.c_[x,z]); _,_,tx,tz=frame(G,G[0][i]); dx=x-G[1][i];dz=z-G[2][i]; return G[0][i]+dx*tx+dz*tz,-dx*tz+dz*tx
_b=D+'bati.pkl'
if not os.path.exists(_b):
    B=[]
    for f in json.load(open(D+'bati.json'))['features'] if isinstance(json.load(open(D+'bati.json')),dict) else json.load(open(D+'bati.json')):
        g=shape(f['geometry'])
        for p in(g.geoms if hasattr(g,'geoms') else[g]): B.append(Polygon([(c[0]-X0,Y0-c[1]) for c in p.exterior.coords]))
    pickle.dump(B,open(_b,'wb'))
BAT=pickle.load(open(_b,'rb'))
class Mesh:
    def __init__(s): s.v=[];s.uv=[];s.i=[];s.t=[];s.im=[];s.n=0
    def add(s,q,keep):
        i=q['i'][keep]
        if not len(i): return
        u,inv=np.unique(i,return_inverse=True); s.v.append(q['v'][u]);s.uv.append(q['uv'][u]);s.i.append(inv.reshape(-1,3)+s.n);s.t.append(np.full(len(i),len(s.im)));s.im.append(q['img']);s.n+=len(u)
    def fin(s): s.v=np.concatenate(s.v);s.uv=np.concatenate(s.uv);s.i=np.concatenate(s.i);s.t=np.concatenate(s.t);return s
def simplifie(v,i,n,agg=5):
    # soudure
    k=np.round(v*200).astype(np.int64); _,a,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); v2=v[a];i2=inv.ravel()[i]; i2=i2[(i2[:,0]!=i2[:,1])&(i2[:,1]!=i2[:,2])&(i2[:,0]!=i2[:,2])]
    if len(i2)>n: v2,i2=fast_simplification.simplify(v2.astype(np.float32),i2.astype(np.int32),target_count=int(n),agg=agg)
    return np.asarray(v2,float),np.asarray(i2)
def cuit(M,v,i,size,dens,pad=2,vis=None):
    "deplie (v,i) et recuit la texture depuis M ; dens = px/m ; renvoie sommets, uv, indices, image"
    at=xatlas.Atlas(); at.add_mesh(v.astype(np.float32),i.astype(np.uint32)); co=xatlas.ChartOptions(); co.max_iterations=1; co.max_cost=2.5; po=xatlas.PackOptions(); po.padding=pad;po.texels_per_unit=dens;po.resolution=size;po.bruteForce=False;po.create_image=False
    for tr in range(8):
        at.generate(co,po)
        if at.atlas_count==1 and at.height<=size and at.width<=size: break
        po.texels_per_unit*=.88
    vm,ii,uv=at[0]; W,H=size,size; ut=uv*[at.width,at.height] ; print('   atlas',at.width,at.height,'charts',at.chart_count,'px/m',round(po.texels_per_unit,1),'util',round(at.utilization,2)) if vis else None
    P=v[vm]
    # raster des triangles (barycentriques) : rendu orthographique open3d dans l'espace uv
    sc=o3d.t.geometry.RaycastingScene(nthreads=2); sc.add_triangles(o3d.core.Tensor(np.c_[ut,np.zeros(len(ut))].astype(np.float32)),o3d.core.Tensor(ii.astype(np.uint32)))
    hh=int(np.ceil(at.height/4)*4); y,x=np.mgrid[0:hh,0:W]; q=np.c_[x.ravel()+.5,y.ravel()+.5,np.zeros(x.size)].astype(np.float32); c=sc.compute_closest_points(o3d.core.Tensor(q)); d=np.hypot(*(c['points'].numpy()-q)[:,:2].T); ok=d<pad*1.5
    tid=c['primitive_ids'].numpy()[ok];b=c['primitive_uvs'].numpy()[ok]; t=ii[tid]; w=np.c_[1-b[:,0]-b[:,1],b[:,0],b[:,1]]; Pt=(P[t]*w[...,None]).sum(1)
    fn=np.cross(P[ii[:,1]]-P[ii[:,0]],P[ii[:,2]]-P[ii[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9
    hs=o3d.t.geometry.RaycastingScene(nthreads=2); hs.add_triangles(o3d.core.Tensor(M.v.astype(np.float32)),o3d.core.Tensor(M.i.astype(np.uint32)))
    c=hs.compute_closest_points(o3d.core.Tensor(Pt.astype(np.float32))); ti=c['primitive_ids'].numpy();b=c['primitive_uvs'].numpy(); t=M.i[ti]; w=np.c_[1-b[:,0]-b[:,1],b[:,0],b[:,1]]; U=(M.uv[t]*w[...,None]).sum(1); im=M.t[ti]
    col=np.zeros((len(ti),3),np.uint8)
    for k in np.unique(im):
        m=im==k; I=cv2.imdecode(np.frombuffer(M.im[k],np.uint8),1); h_,w_=I.shape[:2]; u=np.clip(U[m,0]*w_-.5,0,w_-1).astype(np.float32);vv=np.clip(U[m,1]*h_-.5,0,h_-1).astype(np.float32)
        # réduction : moyenne si le texel cuit est plus gros que la source
        n=m.sum(); r=[]
        for a in range(0,n,30000): r.append(cv2.remap(I,u[a:a+30000,None],vv[a:a+30000,None],cv2.INTER_LINEAR).reshape(-1,3))
        col[m]=np.concatenate(r)
    out=np.zeros((hh*W,3),np.uint8); out[np.flatnonzero(ok)]=col; out=out.reshape(hh,W,3); mask=(~ok).reshape(hh,W).astype(np.uint8)
    # bord : remplissage par le plus proche
    idx=nd.distance_transform_edt(mask,return_distances=False,return_indices=True); out=out[tuple(idx)]
    return P,ut/[W,hh],ii,out,(tid,)
