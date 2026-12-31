from passe1 import *; import subprocess,gc
from nettoie import propre
def occl():
    sc=o3d.t.geometry.RaycastingScene(nthreads=2)
    for c in range(350,358):
        z=np.load(D+f'b1/{c}.npz')
        if len(z['i']): sc.add_triangles(o3d.core.Tensor(z['v'].astype(np.float32)),o3d.core.Tensor(z['i'].astype(np.uint32)))
    for c in [k for k in range(350,359) if os.path.exists(D+f'out/s{k}.bin')]:
        b=open(D+f'out/s{c}.bin','rb').read(); nv,ni=np.frombuffer(b,np.uint32,2); q=np.frombuffer(b,'<f4',6,8); p=np.frombuffer(b,np.uint16,nv*4,32).reshape(-1,4)[:,:3]/65535*q[3:]+q[:3]; ix=np.frombuffer(b,np.uint16 if nv<65536 else np.uint32,ni,32+nv*16).reshape(-1,3); sc.add_triangles(o3d.core.Tensor(p.astype(np.float32)),o3d.core.Tensor(ix.astype(np.uint32)))
    q=np.arange(35064,35536,4.); X,Z,tx,tz=frame(G,q); k=q.astype(int); a=T['NO'][k]-1.8; b=T['BR'][k]+.6; V=np.concatenate([np.c_[X-tz*a,T['hN'][k]-.3,Z+tx*a],np.c_[X-tz*b,T['hS'][k]-.3,Z+tx*b]]); n=len(q); i=np.arange(n-1); sc.add_triangles(o3d.core.Tensor(V.astype(np.float32)),o3d.core.Tensor(np.r_[np.c_[i,i+1,i+n],np.c_[i+1,i+n+1,i+n]].astype(np.uint32)))   # la chaussée masque ce qui est dessous
    return sc
def visib(sc,v,i,s0,s1,av=520,ap=60,pas=14):
    "distance de visibilité minimale (inf si jamais vu)"
    p=v[i]; c=p.mean(1); n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; best=np.full(len(i),np.inf)
    pts=[c]+[c*.35+p[:,k]*.65 for k in range(3)]
    for e in [q for q in np.arange(s0-av,s1+ap,pas) if 35063<q<35792]:
        X,Z,tx,tz=frame(G,np.array([e]))
        for la,h in((3.,1.5),(9.,3.6),(-6.,2.4)):
            E=np.array([X[0]-tz[0]*la,T['hS'][int(e)]+h,Z[0]+tx[0]*la])
            for P in pts:
                d=P-E; L=np.linalg.norm(d,axis=1); m=(L<best)&(L<700)
                if not m.any(): continue
                r=np.c_[np.tile(E,(m.sum(),1)),d[m]/L[m][:,None]].astype(np.float32); t=sc.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy(); ok=t>L[m]-.45; q=np.flatnonzero(m)[ok]; best[q]=np.minimum(best[q],L[m][ok])
    # voisinage : on garde aussi les triangles qui touchent un triangle vu
    kk=np.round(v*50).astype(np.int64); _,wd=np.unique(kk,axis=0,return_inverse=True); wd=wd.ravel()
    for _ in range(2): vv=np.zeros(wd.max()+1,bool); vv[wd[i[np.isfinite(best)]]]=True; w=vv[wd[i]].any(1); best[w&~np.isfinite(best)]=150
    return best
def normales(v,i):
    n=np.zeros_like(v); f=np.cross(v[i[:,1]]-v[i[:,0]],v[i[:,2]]-v[i[:,0]]); 
    for k in range(3): np.add.at(n,i[:,k],f)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
def cuit2(M,v,i,ech,size,dens,pad=2,vis=1):
    "ech : facteur d'échelle de texture par triangle ; un seul atlas"
    at=xatlas.Atlas(); G_=[]; lv=sorted(set(ech.tolist()),reverse=True)
    for e in lv:
        t=i[ech==e]; u,inv=np.unique(t,return_inverse=True); G_.append((u,inv.reshape(-1,3))); at.add_mesh((v[u]*e).astype(np.float32),G_[-1][1].astype(np.uint32))
    co=xatlas.ChartOptions(); co.max_iterations=1; co.max_cost=3; co.normal_deviation_weight=1.6; co.roundness_weight=.01; po=xatlas.PackOptions(); po.padding=pad;po.texels_per_unit=dens;po.resolution=size;po.bruteForce=False;po.create_image=False
    for tr in range(14):
        at.generate(co,po)
        if at.atlas_count==1 and at.height<=size and at.width<=size: break
        po.texels_per_unit*=.9
    VO=[];UV=[];I=[];n=0
    for k in range(len(lv)):
        vm,ii,uv=at[k]; VO.append(G_[k][0][vm]);UV.append(uv*[at.width,at.height]);I.append(ii+n);n+=len(vm)
    vo=np.concatenate(VO);ut=np.concatenate(UV);ii=np.concatenate(I).astype(np.uint32)
    if vis: print('   atlas',at.width,at.height,'px/m',round(po.texels_per_unit,1),'util',round(at.utilization,2),'tri',len(ii))
    return vo,ut,ii,size,min(size,int(np.ceil(at.height/4)*4))
def texture(M,v,vo,ut,ii,W,hh,pad=2,colour=None):
    P=v[vo]; sc=o3d.t.geometry.RaycastingScene(nthreads=2); sc.add_triangles(o3d.core.Tensor(np.c_[ut,np.zeros(len(ut))].astype(np.float32)),o3d.core.Tensor(ii))
    y,x=np.mgrid[0:hh,0:W]; q=np.c_[x.ravel()+.5,y.ravel()+.5,np.zeros(x.size)].astype(np.float32); c=sc.compute_closest_points(o3d.core.Tensor(q)); d=np.hypot(*(c['points'].numpy()-q)[:,:2].T); ok=d<pad*1.5
    tid=c['primitive_ids'].numpy()[ok];b=c['primitive_uvs'].numpy()[ok]; t=ii[tid]; w=np.c_[1-b[:,0]-b[:,1],b[:,0],b[:,1]]; Pt=(P[t]*w[...,None]).sum(1)
    hs=o3d.t.geometry.RaycastingScene(nthreads=2); hs.add_triangles(o3d.core.Tensor(M.v.astype(np.float32)),o3d.core.Tensor(M.i.astype(np.uint32)))
    c=hs.compute_closest_points(o3d.core.Tensor(Pt.astype(np.float32))); ti=c['primitive_ids'].numpy();b=c['primitive_uvs'].numpy(); t=M.i[ti]; w=np.c_[1-b[:,0]-b[:,1],b[:,0],b[:,1]]; U=(M.uv[t]*w[...,None]).sum(1); im=M.t[ti]; col=np.zeros((len(ti),3),np.uint8)
    for k in np.unique(im):
        m=im==k; I=cv2.imdecode(np.frombuffer(M.im[k],np.uint8),1); h_,w_=I.shape[:2]; u=np.clip(U[m,0]*w_-.5,0,w_-1).astype(np.float32);vv=np.clip(U[m,1]*h_-.5,0,h_-1).astype(np.float32)
        col[m]=np.concatenate([cv2.remap(I,u[a:a+30000,None],vv[a:a+30000,None],cv2.INTER_LINEAR).reshape(-1,3) for a in range(0,m.sum(),30000)])
    out=np.zeros((hh*W,3),np.uint8); out[np.flatnonzero(ok)]=col; out=out.reshape(hh,W,3); idx=nd.distance_transform_edt((~ok).reshape(hh,W),return_distances=False,return_indices=True); return out[tuple(idx)]
def ecrire(f,P,N,uv,ii):
    "binaire : [nv,ni,lo xyz,etendue] puis pos u16x4, nor i8x4, uv u16x2, idx"
    lo=P.min(0);ex=(P.max(0)-lo).clip(1e-3); nv=len(P); h=np.array([nv,ii.size],np.uint32).tobytes()+np.r_[lo,ex].astype('<f4').tobytes()
    p=np.zeros((nv,4),np.uint16);p[:,:3]=np.round((P-lo)/ex*65535); n=np.zeros((nv,4),np.int8);n[:,:3]=np.round(N*127); u=np.round(np.clip(uv,0,1)*65535).astype(np.uint16)
    ix=ii.astype(np.uint16 if nv<65536 else np.uint32); open(f,'wb').write(h+p.tobytes()+n.tobytes()+u.tobytes()+ix.tobytes())
def ktx(L,q=200):
    a=[]; 
    for s,d in L: a+=[s,d]
    r=subprocess.run(['node','/tmp/k/enc.mjs',str(q)]+a,cwd='/tmp/k',capture_output=True,text=True); 
    if r.returncode: print(r.stderr[-800:])
OUT=D+'out/'; os.makedirs(OUT,exist_ok=True)
def adoucir(im): # éclaircit les ombres portées cuites et retire le voile bleu
    f=im.astype(np.float32)/255; f=f**.86; f[...,0]*=.965; return np.clip(f*255,0,255).astype(np.uint8)
def chunk(c,sc,size=2048,nmax=26000):
    t=time.time(); z=np.load(D+f'b1/{c}.npz'); v,i=z['v'],z['i']; s0,s1=c*100,c*100+100
    if not len(i): return
    best=visib(sc,v,i,s0,s1); k=np.isfinite(best); i=i[k];best=best[k]; 
    i,_=propre(v,i); best=visib(sc,v,i,s0,s1,pas=28); best[~np.isfinite(best)]=150
    if 0:
        import loin; i=loin.gros(v,i,60); best=visib(sc,v,i,s0,s1,pas=28); best[~np.isfinite(best)]=150
    if len(i)<50: return
    if len(i)>nmax: v,i=simplifie(v,i,nmax); best=visib(sc,v,i,s0,s1,pas=28); best[~np.isfinite(best)]=150
    M=Mesh()
    for f in choisir(s0,s1,0,130): tri1(M,f,s0,s1)
    M.fin(); ech=np.where(best<48,1.,np.where(best<110,.6,.33)); vo,ut,ii,W,H=cuit2(M,v,i,ech,size,20); im=adoucir(texture(M,v,vo,ut,ii,W,H))
    ecrire(OUT+f'b{c}.bin',v[vo],normales(v,i)[vo],ut/[W,H],ii); cv2.imwrite(OUT+f'b{c}.png',im); print(c,len(ii),im.shape,round(time.time()-t),flush=True)
if __name__=='__main__':
    sc=occl(); C=[int(a) for a in sys.argv[1:]] or range(350,358)
    for c in C: chunk(c,sc,2048,24000)
