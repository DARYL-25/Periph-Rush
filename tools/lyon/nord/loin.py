from passe2 import *; from crawl import get as cget; from telech import region
def gros(v,i,amin):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    k=np.round(v*4).astype(np.int64); _,inv=np.unique(k,axis=0,return_inverse=True); j=inv.ravel()[i]; n=j.max()+1; g=coo_matrix((np.ones(len(j)*2),(np.r_[j[:,0],j[:,1]],np.r_[j[:,1],j[:,2]])),(n,n)); q,l=cc(g,False); t=l[j[:,0]]; p=v[i]; a=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2; A=np.bincount(t,a,q); return i[A[t]>amin]
def lsl(c):
    return sl(c[:,0],c[:,2])
def prends(M,f,fn):
    for q in load(f):
        v=q['v']; v[:,1]-=H0+GEO; c=v[q['i']].mean(1); M.add(q,fn(c)&(c[:,1]>-2.3))
def hors(c):  # hors des tronçons proches
    s,l=lsl(c); return ~((s>=21000)&(s<24900)&(np.abs(l)<114)),s,l
def dist_route(c):
    from scipy.spatial import cKDTree
    global K2
    try:K2
    except NameError:K2=cKDTree(np.c_[G[1][20800:],G[2][20800:]])
    return K2.query(c[:,[0,2]])[0]
def lots():
    B=bornes(); L={}
    def grp(cx,cz):
        s,l=sl(np.array([cx]),np.array([cz])); d=dist_route(np.array([[cx,0,cz]]))[0]; return s[0],l[0],d
    for f,lv,Dd in PARTS:
        b=B[f]; s,l,d=grp((b[0]+b[2])/2,(b[1]+b[3])/2); half=max(b[2]-b[0],b[3]-b[1])/2
        if lv>=2 and Dd<420: L.setdefault(('xm',int(np.clip((s-20800)//480,0,7)),0),[]).append(f)
        elif Dd>=420 or lv==1: L.setdefault(('xf',int(s>22900),int(l>0)),[]).append(f)
    return L
def horizon():
    d=json.load(open(cget('pyramid/tileset.json'))); o=[]
    def w(n):
        b=region(n); c=[(b[0]+b[2])/2,(b[1]+b[3])/2]; e=n['geometricError']; g1=G[1][20950:];g2=G[2][20950:];x=np.maximum(np.maximum(b[0]-g1,g1-b[2]),0);z=np.maximum(np.maximum(b[1]-g2,g2-b[3]),0); D0=np.hypot(x,z).min()
        if D0>9000: return
        k=n.get('children',[]); u=n['content']['uri']
        if u.startswith('../'): 
            if D0>860: o.append(u[3:] ); 
            return
        if e<max(4.6,D0/260) or not k: o.append('pyramid/'+u); return
        for c in k: w(c)
    w(d['root']); return o
def reste(M,nom,cible,size,dens,sc,nmax0,bornes_d):
    n=len(M.i); v,i=simplifie(M.v,M.i,nmax0,7); np.savez(D+f'b1/{nom}.npz',v=v,i=i); return n
def geo(F,fn,n):
    'géométrie seule, simplifiée par lots pour tenir en mémoire'
    V=[];I=[];nv=0;M=Mesh();tot=0
    def vide():
        nonlocal M,nv
        if not M.i: return
        M.fin(); v,i=simplifie(M.v,M.i,max(3000,len(M.i)*.14),7); V.append(v);I.append(i+nv);nv+=len(v); M=Mesh()
    for f in F:
        prends(M,f,fn)
        for q in range(len(M.im)): M.im[q]=None
        if sum(map(len,M.i))>450000: tot+=sum(map(len,M.i)); vide()
    tot+=sum(map(len,M.i)); vide(); return tot,*simplifie(np.concatenate(V),np.concatenate(I),n,7)
if __name__=='__main__':
    act=sys.argv[1]; L=lots(); H=horizon() if act in('h','p1') else None
    if act=='p1':
        for k,F in L.items():
            nom=''.join(map(str,k)); 
            if os.path.exists(D+f'b1/{nom}.npz'): continue
            t=time.time(); tot,v,i=geo(F,lambda c:hors(c)[0],120000 if k[0]=='xm' else 160000); np.savez(D+f'b1/{nom}.npz',v=v,i=i); print(nom,len(F),tot,len(i),round(time.time()-t),flush=True)
        if os.path.exists(D+'b1/xh.npz'): sys.exit()
        from concurrent.futures import ThreadPoolExecutor
        print('horizon',len(H)); H=[h if h.endswith('.b3dm') else h.replace('tileset.json','u-00000.b3dm') for h in dict.fromkeys(H)]; H=list(dict.fromkeys(H)); print(H[:3])
        with ThreadPoolExecutor(6) as ex: list(ex.map(cget,H))
        tot,v,i=geo(H,lambda c:dist_route(c)>860,300000); np.savez(D+'b1/xh.npz',v=v,i=i); json.dump(H,open(D+'horizon.json','w')); print('h',tot,len(i))
    if act=='p2':
        import glob
        noms=sys.argv[2:] or [''.join(map(str,k)) for k in L]+['xh']; B=bornes(); sc=occl()
        for g in glob.glob(D+'b1/x*.npz'):
            z=np.load(g)
            if len(z['i']): sc.add_triangles(o3d.core.Tensor(z['v'].astype(np.float32)),o3d.core.Tensor(z['i'].astype(np.uint32)))
        E=[]
        for e in np.arange(20950,24480,45):
            X,Z,tx,tz=frame(G,np.array([float(e)])); E.append([X[0]-tz[0]*6,T['hS'][int(e)]+2.6,Z[0]+tx[0]*6])
        E=np.array(E)
        def vis(v,i,eps):
            p=v[i]; c=p.mean(1); best=np.full(len(i),np.inf); pts=[c]+[c*.4+p[:,k]*.6 for k in range(3)]
            for e in E:
                for P in pts:
                    d=P-e; Ld=np.linalg.norm(d,axis=1); m=Ld<best*.85
                    if not m.any(): continue
                    r=np.c_[np.tile(e,(m.sum(),1)),d[m]/Ld[m][:,None]].astype(np.float32); t=sc.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy(); ok=t>Ld[m]*(1-.004)-eps; q=np.flatnonzero(m)[ok]; best[q]=Ld[m][ok]
            vv=np.zeros(len(v),bool); vv[i[np.isfinite(best)]]=True; w=vv[i].sum(1)>=2; best[w&~np.isfinite(best)]=9e3; return best
        P_=dict(m=(17000,2048,6.5,.8),f=(16000,2048,2.4,2.),h=(42000,2048,.55,8.)); K_=lambda n:n[1]
        for nom in noms:
            if os.path.exists(OUT+nom+'.png'): continue
            t=time.time(); nmax,size,dens,eps=P_[nom[1]]; moitie=nom[-1] if nom[-1] in 'abcd' else ''; nom0=nom.rstrip('abcd') if moitie else nom; z=np.load(D+f'b1/{nom0}.npz'); v,i=z['v'],z['i']; v,i=simplifie(v,i,dict(m=46000,f=52000,h=90000)[nom[1]],7); b=vis(v,i,eps); k=np.isfinite(b)
            _,w_=np.unique(np.round(v*8).astype(np.int64),axis=0,return_inverse=True); w_=w_.ravel()
            for _ in range(1): vv=np.zeros(w_.max()+1,bool); vv[w_[i[k]]]=True; k|=vv[w_[i]].any(1)
            print(nom,len(i),'vus',k.sum(),flush=True)
            if k.sum()<30: continue
            i=i[k]; i=gros(v,i,150 if nom[1]=='m' else 500); print('  nettoyé',len(i))
            pp=v[i]; e_=np.stack([np.linalg.norm(pp[:,a]-pp[:,(a+1)%3],axis=1) for a in range(3)],1); ar=np.linalg.norm(np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]),axis=1)/2; lg=e_.max(1); i=gros(v,i,260 if nom[1]=='m' else 900); print('  final',len(i))
            if moitie:
                c=v[i].mean(1); a_=np.argsort(np.argsort(c[:,0]))*2//len(c); b_=np.zeros(len(c),int)
                for q in(0,1): m_=a_==q; b_[m_]=np.argsort(np.argsort(c[m_,2]))*2//m_.sum()
                i=i[(a_*2+b_)=='abcd'.index(moitie)]
            c=v[i].mean(1); dm=np.min(np.linalg.norm(c[:,None]-E[None],axis=2),1)
            if nom[1]=='m': ech=np.where(dm<230,1.,np.where(dm<380,.6,.4))
            elif nom[1]=='f': ech=np.where(dm<700,1.,.7)
            else: ech=np.where(dm<1500,1.,np.where(dm<3000,.5,.25))
            if nom=='xh': F=json.load(open(D+'horizon.json')); vis_c=set(map(tuple,np.floor(c[:,[0,2]]/30).astype(int).tolist())); vis_c={(a+x_,b_+z_) for a,b_ in vis_c for x_ in(-1,0,1) for z_ in(-1,0,1)}; vk=np.array(sorted(a*100000+b_ for a,b_ in vis_c)); fn=lambda c:np.isin(np.floor(c[:,0]/30).astype(np.int64)*100000+np.floor(c[:,2]/30).astype(np.int64),vk)
            else:
                key=[q for q in L if ''.join(map(str,q))==nom0][0]; F=L[key]; pp=v[i]; S_=[pp[:,0]*(1-u-w_)+pp[:,1]*u+pp[:,2]*w_ for u in np.linspace(0,1,7) for w_ in np.linspace(0,1,7) if u+w_<=1.001]; q_=np.unique(np.floor(np.concatenate(S_)[:,[0,2]]/12).astype(int),axis=0); cell={(a_+x_,b_+z_) for a_,b_ in q_.tolist() for x_ in(-1,0,1) for z_ in(-1,0,1)}; F=[f for f in F if any((a,b_) in cell for a in range(int(B[f][0]//12)-0,int(B[f][2]//12)+1) for b_ in range(int(B[f][1]//12),int(B[f][3]//12)+1))]; fn=lambda c:np.ones(len(c),bool)
            M=Mesh()
            for f in F: prends(M,f,fn)
            M.fin(); print('  ',len(F),'fichiers',len(M.i),flush=True); vo,ut,ii,W,H=cuit2(M,v,i,ech,size,dens); im=adoucir(texture(M,v,vo,ut,ii,W,H)); ecrire(OUT+nom+'.bin',v[vo],normales(v,i)[vo],ut/[W,H],ii); cv2.imwrite(OUT+nom+'.png',im); print(nom,len(ii),im.shape,round(time.time()-t),flush=True); del M; gc.collect()
