# fonds lointains des deux tranchées : « oa » (Saône / Rochecardon) et « ob » (porte de Vaise)
from passe2 import *; import loin as LO, gc
from loin import gros,prends,geo
LO.OUT=OUT
Z={'oa':(28222,28420,282,285),'ob':(29568,29999,295,301)}
for nom0 in sys.argv[1:]:
    nom=nom0[:2]; part=nom0[2:]
    a0,a1,c0,c1=Z[nom]; t=time.time(); B=bornes(); E=[]
    for e in np.arange(a0+4,a1,16.):
        X,Zz,tx,tz=frame(G,np.array([e])); 
        for la in(3.,8.): E.append([X[0]-tz[0]*la,T['hS'][int(e)]+2.8,Zz[0]+tx[0]*la])
    E=np.array(E); 
    def fn(c):
        s,l=sl(c[:,0],c[:,2]); pr=(s>=c0*100)&(s<c1*100+100)&(np.abs(l)<114); d=np.min(np.hypot(c[:,0][:,None]-E[None,::4,0],c[:,2][:,None]-E[None,::4,2]),1); return ~pr&(d<1500)
    F=[]
    for f,lv,_ in PARTS:
        b=B[f]; dx=np.maximum(np.maximum(b[0]-E[:,0],E[:,0]-b[2]),0);dz=np.maximum(np.maximum(b[1]-E[:,2],E[:,2]-b[3]),0); d=np.hypot(dx,dz).min()
        if lv>=2 and d<430 or lv==1 and d<1500: F.append(f)
    g=D+f'b1/{nom}.npz'
    if not os.path.exists(g): tot,v,i=geo(F,fn,150000); np.savez(g,v=v,i=i); print(nom,len(F),tot,len(i),round(time.time()-t),flush=True)
    z=np.load(g); v,i=z['v'],z['i']; v,i=simplifie(v,i,70000,7); sc=occl(); sc.add_triangles(o3d.core.Tensor(v.astype(np.float32)),o3d.core.Tensor(i.astype(np.uint32)))
    p=v[i]; c=p.mean(1); best=np.full(len(i),np.inf); pts=[c]+[c*.4+p[:,k]*.6 for k in range(3)]
    for e in E:
        for P in pts:
            d=P-e; Ld=np.linalg.norm(d,axis=1); m=Ld<best*.85
            if not m.any(): continue
            r=np.c_[np.tile(e,(m.sum(),1)),d[m]/Ld[m][:,None]].astype(np.float32); th=sc.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy(); ok=th>Ld[m]*.996-1.2; q=np.flatnonzero(m)[ok]; best[q]=Ld[m][ok]
    k=np.isfinite(best); _,w_=np.unique(np.round(v*8).astype(np.int64),axis=0,return_inverse=True); w_=w_.ravel(); vv=np.zeros(w_.max()+1,bool); vv[w_[i[k]]]=True; k|=vv[w_[i]].any(1); print(nom,len(i),'vus',k.sum(),flush=True)
    i=gros(v,i[k],180); print('gardés',len(i)); 
    if len(i)>26000: v,i=simplifie(v,i,26000,60)
    c=v[i].mean(1); a_=np.argsort(np.argsort(c[:,0]))*2//len(c); i=i[a_=='ab'.index(part)]; print('tri',len(i)); nom=nom0; c=v[i].mean(1); dm=np.min(np.linalg.norm(c[:,None]-E[None,::3],axis=2),1); ech=np.where(dm<230,1.,np.where(dm<450,.6,.35)); q_=np.unique(np.floor(np.concatenate([v[i].reshape(-1,3),c])[:,[0,2]]/12).astype(int),axis=0); cell={(a_+x_,b_+z_) for a_,b_ in q_.tolist() for x_ in(-1,0,1) for z_ in(-1,0,1)}
    F2=[f for f in F if any((a,b_) in cell for a in range(int(B[f][0]//12),int(B[f][2]//12)+1) for b_ in range(int(B[f][1]//12),int(B[f][3]//12)+1))]; ck=np.array(sorted(a*100000+b for a,b in cell)); f3=lambda c:fn(c)&np.isin(np.floor(c[:,0]/12).astype(np.int64)*100000+np.floor(c[:,2]/12).astype(np.int64),ck)
    M=Mesh()
    for f in F2: prends(M,f,f3)
    M.fin(); print(len(F2),len(M.i),flush=True); vo,ut,ii,W,H=cuit2(M,v,i,ech,2048,6.5); im=adoucir(texture(M,v,vo,ut,ii,W,H)); ecrire(OUT+nom+'.bin',v[vo],normales(v,i)[vo],ut/[W,H],ii); cv2.imwrite(OUT+nom+'.png',im); print(nom,len(ii),round(time.time()-t),flush=True); del M; gc.collect()
