# chaussée vue de dessus d'après le photomaillage (sans véhicules)
from passe1 import *; RS,RL=.05,.06
import releve as RV
HM=np.load(D+'mid.npy')
def hN_(s,l):
    'cote attendue à gauche : chaussée du milieu, sinon chaussée d en face'
    s=np.asarray(s); i=np.clip(s.astype(int),0,17900); m=(s>=14857)&(s<=15740)&(l>RV.I(RV.MG,s)-.6)&(l<RV.I(RV.MD,s)+.4); return np.where(m,HM[i],T['hN'][i])
def bornes_rt(s0):
    k=np.arange(s0,min(s0+101,len(T['s']))); f=np.zeros(len(k),bool)
    for u,v,_ in RV.FACE: f|=(k>=u)&(k<=v)
    a=(T['NO'][k][f].min()-1.6) if f.any() else -1.5
    for P_ in(RV.BL,RV.BL2,RV.BL3):
        j=(k>=P_[0][0])&(k<=P_[-1][0]); a=min(a,RV.I(P_,k[j]).min()-.8) if j.any() else a
    if s0+100>14857 and s0<15740: a=min(a,-16.)
    return np.floor(max(a,-27.5)),np.ceil(T['BR'][k].max()+.6)
def vue(c):
    s0=c*100; s=np.arange(s0,s0+100,RS)+RS/2; i=np.clip(s.astype(int),0,17900); p=0; a,b=bornes_rt(s0); lat=np.arange(a,b,RL)
    M=Mesh()
    for f in choisir(s0,s0+100,0,24):
        for q in load(f):
            v=q['v']; v[:,1]-=H0+GEO; cc=v[q['i']].mean(1); ss,l=sl(cc[:,0],cc[:,2]); hh=T['hS'][np.clip(ss.astype(int),0,17900)]; M.add(q,(ss>s0-2)&(ss<s0+102)&(l>a-2)&(l<b+2)&(np.abs(cc[:,1]-np.where(l<-1,hN_(ss,l),hh))<2.0))
    M.fin(); sc=o3d.t.geometry.RaycastingScene(nthreads=2); sc.add_triangles(o3d.core.Tensor(M.v.astype(np.float32)),o3d.core.Tensor(M.i.astype(np.uint32)))
    X,Z,tx,tz=frame(G,np.minimum(s,17900)); x=X[None]-tz[None]*lat[:,None];z=Z[None]+tx[None]*lat[:,None]; h=np.where(lat[:,None]<-1,hN_(np.broadcast_to(s[None],(len(lat),len(s))),np.broadcast_to(lat[:,None],(len(lat),len(s)))),T['hS'][i][None]); 
    r=np.stack([x,h+1.9,z,x*0,x*0-1,x*0],-1).reshape(-1,6).astype(np.float32); o=sc.cast_rays(o3d.core.Tensor(r)); t=o['t_hit'].numpy(); ok=np.isfinite(t); ti=o['primitive_ids'].numpy()[ok].astype(int); b_=o['primitive_uvs'].numpy()[ok]; tt=M.i[ti]; w=np.c_[1-b_[:,0]-b_[:,1],b_[:,0],b_[:,1]]; U=(M.uv[tt]*w[...,None]).sum(1); im=M.t[ti]; col=np.zeros((ok.sum(),3),np.uint8)
    for k in np.unique(im):
        m=im==k; I=cv2.imdecode(np.frombuffer(M.im[k],np.uint8),1); h_,w_=I.shape[:2]; u=np.clip(U[m,0]*w_-.5,0,w_-1).astype(np.float32);vv=np.clip(U[m,1]*h_-.5,0,h_-1).astype(np.float32); col[m]=np.concatenate([cv2.remap(I,u[a_:a_+30000,None],vv[a_:a_+30000,None],cv2.INTER_LINEAR).reshape(-1,3) for a_ in range(0,m.sum(),30000)])
    out=np.zeros((len(lat)*len(s),3),np.uint8); out[np.flatnonzero(ok)]=col; out=out.reshape(len(lat),len(s),3); kk=ok.reshape(len(lat),len(s))
    if not kk.all(): idx=nd.distance_transform_edt(~kk,return_distances=False,return_indices=True); out=out[tuple(idx)]
    return out,a,kk
if __name__=='__main__':
    os.makedirs(D+'rt',exist_ok=True)
    for c in [int(q) for q in sys.argv[1:]] or range(141,179):
        im,a,kk=vue(c); cv2.imwrite(D+f'rt/{c}.png',im); json.dump([float(a),im.shape[0]],open(D+f'rt/{c}.json','w')); print(c,im.shape,round(kk.mean(),2),flush=True)
