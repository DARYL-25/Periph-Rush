import shapely.affinity
# chaussée vue de dessus d'après le photomaillage (sans véhicules)
from passe1 import *; RS,RL=.05,.06
import releve as RV
HM=np.load(D+'mid.npy')
def hN_(s,l):
    'cote attendue à gauche : chaussée du milieu, sinon chaussée d en face'
    s=np.asarray(s); i=np.clip(s.astype(int),0,21150); m=(s>=14857)&(s<=15740)&(l>RV.I(RV.MG,s)-.6)&(l<RV.I(RV.MD,s)+.4); return np.where(m,HM[i],T['hN'][i])
def bornes_rt(s0):
    k=np.arange(s0,min(s0+101,len(T['s']))); f=np.zeros(len(k),bool)
    for u,v,_ in RV.FACE: f|=(k>=u)&(k<=v)
    a=(T['NO'][k][f].min()-1.6) if f.any() else -1.5
    for P_ in(RV.BL,RV.BL2,RV.BL3):
        j=(k>=P_[0][0])&(k<=P_[-1][0]); a=min(a,RV.I(P_,k[j]).min()-.8) if j.any() else a
    if s0+100>14857 and s0<15740: a=min(a,-16.)
    return np.floor(max(a,-27.5)),np.ceil(T['BR'][k].max()+.6)
def vue(c):
    s0=c*100; s=np.arange(s0,s0+100,RS)+RS/2; i=np.clip(s.astype(int),0,21150); p=0; a,b=bornes_rt(s0); lat=np.arange(a,b,RL)
    M=Mesh()
    for f in choisir(s0,s0+100,0,24):
        for q in load(f):
            v=q['v']; v[:,1]-=H0+GEO; cc=v[q['i']].mean(1); ss,l=sl(cc[:,0],cc[:,2]); hh=T['hS'][np.clip(ss.astype(int),0,21150)]; M.add(q,(ss>s0-2)&(ss<s0+102)&(l>a-2)&(l<b+2)&(np.abs(cc[:,1]-np.where(l<-1,hN_(ss,l),hh))<2.0))
    if c==180: return tunnel(np.zeros((len(lat),len(s),3),np.uint8),a,np.zeros((len(lat),len(s)),bool),s,lat)
    M.fin(); sc=o3d.t.geometry.RaycastingScene(nthreads=2); sc.add_triangles(o3d.core.Tensor(M.v.astype(np.float32)),o3d.core.Tensor(M.i.astype(np.uint32)))
    X,Z,tx,tz=frame(G,np.minimum(s,21150)); x=X[None]-tz[None]*lat[:,None];z=Z[None]+tx[None]*lat[:,None]; h=np.where(lat[:,None]<-1,hN_(np.broadcast_to(s[None],(len(lat),len(s))),np.broadcast_to(lat[:,None],(len(lat),len(s)))),T['hS'][i][None]); 
    r=np.stack([x,h+1.9,z,x*0,x*0-1,x*0],-1).reshape(-1,6).astype(np.float32); o=sc.cast_rays(o3d.core.Tensor(r)); t=o['t_hit'].numpy(); ok=np.isfinite(t); ti=o['primitive_ids'].numpy()[ok].astype(int); b_=o['primitive_uvs'].numpy()[ok]; tt=M.i[ti]; w=np.c_[1-b_[:,0]-b_[:,1],b_[:,0],b_[:,1]]; U=(M.uv[tt]*w[...,None]).sum(1); im=M.t[ti]; col=np.zeros((ok.sum(),3),np.uint8)
    for k in np.unique(im):
        m=im==k; I=cv2.imdecode(np.frombuffer(M.im[k],np.uint8),1); h_,w_=I.shape[:2]; u=np.clip(U[m,0]*w_-.5,0,w_-1).astype(np.float32);vv=np.clip(U[m,1]*h_-.5,0,h_-1).astype(np.float32); col[m]=np.concatenate([cv2.remap(I,u[a_:a_+30000,None],vv[a_:a_+30000,None],cv2.INTER_LINEAR).reshape(-1,3) for a_ in range(0,m.sum(),30000)])
    out=np.zeros((len(lat)*len(s),3),np.uint8); out[np.flatnonzero(ok)]=col; out=out.reshape(len(lat),len(s),3); kk=ok.reshape(len(lat),len(s))
    if c in(179,181): out,a,kk=tunnel(out,a,kk,s,lat)
    if not kk.all(): idx=nd.distance_transform_edt(~kk,return_distances=False,return_indices=True); out=out[tuple(idx)]
    out=sous_ponts(out,s,lat,X,Z,tx,tz)
    return out,a,kk
def ombre(s,t):
    X,Z,a,b=[float(v[0]) for v in frame('G',np.array([float(s)]))]; return a*t,b*t
def sous_ponts(out,s,lat,X,Z,tx,tz):
    'sous les ponts la chaussée est reprise 26 ou 39 m plus loin (période des traits : 13 m)'
    import ponts_def as PD, shapely
    U=shapely.union_all([PD.polyg(PD.nv(k)).buffer(2.2) for k in PD.NV]+[shapely.affinity.translate(PD.polyg(PD.nv(k)).buffer(1.),float(dx_),float(dz_)) for k,s_ in(('V17',19300),('V18',19340)) for t_ in(4,8,12,15) for dx_,dz_ in[ombre(s_,t_)]]+[PD.polyg(PD.tranchee()).buffer(1.5)]); 
    x=X[None]-tz[None]*lat[:,None];z=Z[None]+tx[None]*lat[:,None]
    if not U.intersects(shapely.box(x.min(),z.min(),x.max(),z.max())): return out
    m=shapely.contains_xy(U,x,z)&(s[None]>18190)|(s[None]>18889)&(s[None]<18912)&(lat[:,None]>11.6); o=out.copy(); n=out.shape[1]; J=np.arange(n)
    for d in[e*k for k in range(26,92,13) for e in(1,-1)]:
        q=J+int(d/RS); ok=(q>=0)&(q<n); k=np.zeros_like(m); k[:,ok]=m[:,ok]&~m0(m,s)[:,q[ok]]; r,c_=np.nonzero(k); o[r,c_]=out[r,q[c_]]; m=m&~k
    return o
def m0(m,s):
    global _M0
    if _M0[0]!=s[0]: _M0=(s[0],m.copy())
    return _M0[1]
_M0=(None,None)
_REF=None
def tunnel(out,a,kk,s,lat):
    'sous la tranchée couverte la route est invisible du ciel : enrobé et lignes repris juste avant l entrée, en miroir'
    global _REF
    if _REF is None:
        L=[]
        for c_ in(177,178): j_=json.load(open(f'/home/claude/lyon5/rt/{c_}.json')); im_=cv2.imread(f'/home/claude/lyon5/rt/{c_}.png'); L.append((j_[0],im_))
        im9,a9,_=vue0(179); L.append((a9,im9)); a0=max(q[0] for q in L); n0=min(int((q[0]+q[1].shape[0]*RL-a0)/RL) for q in L); _REF=(a0,np.concatenate([q[1][int(round((a0-q[0])/RL)):][:n0] for q in L],1))
    a0,R=_REF; fin=np.interp(lat,(-22,20.5),(18160,18174)); m=(s[None]>=17937)&(s[None]<fin[:,None]); u=(s-17937)%112; u=np.where(((s-17937)//112)%2==0,17878-u,17766+u); ix=np.clip(((u-17700)/RS).astype(int),0,R.shape[1]-1); iy=np.clip(((np.clip(lat,-19.2,16.9)-a0)/RL).astype(int),0,R.shape[0]-1); t=R[iy][:,ix].astype(np.float32); f_=1-.48*np.clip((s-17940)/26,0,1)*np.clip((18166-s)/22,0,1); t=np.clip(t*f_[None,:,None]*(1-(1-np.array([.80,.93,1.0]))*((1-f_)/.48)[None,:,None]),0,255).astype(np.uint8); out=out.copy(); out[m]=t[m]; kk=kk|m; return out,a,kk
def vue0(c):
    global _REF; _REF=(0,None); f=tunnel.__globals__['tunnel']; tunnel.__globals__['tunnel']=lambda o,a,k,s,l:(o,a,k); r=vue(c); tunnel.__globals__['tunnel']=f; _REF=None; return r
if __name__=='__main__':
    os.makedirs(D+'rt',exist_ok=True)
    for c in [int(q) for q in sys.argv[1:]] or range(179,210):
        im,a,kk=vue(c); cv2.imwrite(D+f'rt/{c}.png',im); json.dump([float(a),im.shape[0]],open(D+f'rt/{c}.json','w')); print(c,im.shape,round(kk.mean(),2),flush=True)
