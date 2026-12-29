# chaussée vue de dessus d'après le photomaillage (sans véhicules)
from passe1 import *; RS,RL=.05,.06
def vue(c):
    s0=c*100; s=np.arange(s0,s0+100,RS)+RS/2; i=np.clip(s.astype(int),0,3299); p=5.4 if 2100<=s0<2500 else 0; a=np.floor(T['NO'][s0:s0+101].min()-max(p,1.6)); b=np.ceil(T['SR'][s0:s0+101].max()+max(p,2.2)); lat=np.arange(a,b,RL)
    M=Mesh()
    for f in choisir(s0,s0+100,0,24):
        for q in load(f):
            v=q['v']; v[:,1]-=H0+GEO; cc=v[q['i']].mean(1); ss,l=sl(cc[:,0],cc[:,2]); hh=T['hS'][np.clip(ss.astype(int),0,3299)]; M.add(q,(ss>s0-2)&(ss<s0+102)&(l>a-2)&(l<b+2)&(np.abs(cc[:,1]-np.where(l<-1,T['hN'][np.clip(ss.astype(int),0,3299)],hh))<2.0))
    M.fin(); sc=o3d.t.geometry.RaycastingScene(nthreads=2); sc.add_triangles(o3d.core.Tensor(M.v.astype(np.float32)),o3d.core.Tensor(M.i.astype(np.uint32)))
    X,Z,tx,tz=frame(G,np.minimum(s,3298)); x=X[None]-tz[None]*lat[:,None];z=Z[None]+tx[None]*lat[:,None]; h=np.where(lat[:,None]<-1,T['hN'][i][None],T['hS'][i][None]); 
    r=np.stack([x,h+1.9,z,x*0,x*0-1,x*0],-1).reshape(-1,6).astype(np.float32); o=sc.cast_rays(o3d.core.Tensor(r)); t=o['t_hit'].numpy(); ok=np.isfinite(t); ti=o['primitive_ids'].numpy()[ok].astype(int); b_=o['primitive_uvs'].numpy()[ok]; tt=M.i[ti]; w=np.c_[1-b_[:,0]-b_[:,1],b_[:,0],b_[:,1]]; U=(M.uv[tt]*w[...,None]).sum(1); im=M.t[ti]; col=np.zeros((ok.sum(),3),np.uint8)
    for k in np.unique(im):
        m=im==k; I=cv2.imdecode(np.frombuffer(M.im[k],np.uint8),1); h_,w_=I.shape[:2]; u=np.clip(U[m,0]*w_-.5,0,w_-1).astype(np.float32);vv=np.clip(U[m,1]*h_-.5,0,h_-1).astype(np.float32); col[m]=np.concatenate([cv2.remap(I,u[a_:a_+30000,None],vv[a_:a_+30000,None],cv2.INTER_LINEAR).reshape(-1,3) for a_ in range(0,m.sum(),30000)])
    out=np.zeros((len(lat)*len(s),3),np.uint8); out[np.flatnonzero(ok)]=col; out=out.reshape(len(lat),len(s),3); kk=ok.reshape(len(lat),len(s))
    if not kk.all(): idx=nd.distance_transform_edt(~kk,return_distances=False,return_indices=True); out=out[tuple(idx)]
    return out,a,kk
if __name__=='__main__':
    os.makedirs(D+'rt',exist_ok=True)
    for c in [int(q) for q in sys.argv[1:]] or range(33):
        im,a,kk=vue(c); cv2.imwrite(D+f'rt/{c}.png',im); json.dump([float(a),im.shape[0]],open(D+f'rt/{c}.json','w')); print(c,im.shape,round(kk.mean(),2),flush=True)
