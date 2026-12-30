from mus3 import *
import open3d as o3d
def net(cible=9000,vb=1):
    z=np.load('/tmp/mus4.npz'); v,i,lab,PN,PC,c=z['v'],z['i'],z['lab'],z['PN'],z['PC'],z['c']; k=lab>=0; i=i[k];lab=lab[k]
    # plans voisins presque confondus : réunis
    N=np.cross(v[i[:,1]]-v[i[:,0]],v[i[:,2]]-v[i[:,0]]); A=np.linalg.norm(N,axis=1)/2; C=v[i].mean(1); e=np.sort(np.r_[i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]],1); t=np.tile(np.arange(len(i)),3); o=np.lexsort((e[:,1],e[:,0])); e,t=e[o],t[o]; sm=(e[1:]==e[:-1]).all(1); a,b=t[:-1][sm],t[1:][sm]
    for z_ in range(6):
        ar=np.bincount(lab,A,minlength=len(PN)); P=np.unique(np.sort(np.c_[lab[a],lab[b]],1),axis=0); P=P[P[:,0]!=P[:,1]]; q=[]
        for x,y in P:
            d=max(abs((PC[x]-PC[y])@PN[y]),abs((PC[x]-PC[y])@PN[x])); co=PN[x]@PN[y]; pt=min(ar[x],ar[y])
            if (co>.982 and d<.7) or (pt<9 and co>.80 and d<1.0) or (pt<3 and co>.45): q.append((pt,x,y))
        if not q: break
        vu=set(); 
        for _,x,y in sorted(q):
            if x in vu or y in vu: continue
            vu|={x,y}; g,p=(x,y) if ar[x]>=ar[y] else (y,x); lab[lab==p]=g; j=lab==g; n_=(np.cross(v[i[j][:,1]]-v[i[j][:,0]],v[i[j][:,2]]-v[i[j][:,0]])).sum(0); PN[g]=n_/np.linalg.norm(n_); PC[g]=(C[j]*A[j][:,None]).sum(0)/A[j].sum()
    print('plans',len(np.unique(lab)))
    # sommets ramenés à l'intersection des plans voisins
    inc=[set() for _ in range(len(v))]
    for t,l_ in zip(i,lab): 
        for q in t: inc[q].add(l_)
    w=v.copy()
    for q,s_ in enumerate(inc):
        if not s_: continue
        L=list(s_); n=PN[L]; d=(n*PC[L]).sum(1); e=.03 if len(L)<3 else .01; M=n.T@n+e*np.eye(3); x=np.linalg.solve(M,n.T@d+e*v[q]); dx=x-v[q]; r=np.linalg.norm(dx); w[q]=v[q]+dx*min(1,1.6/max(r,1e-9))
    m=o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(w),o3d.utility.Vector3iVector(i)); m.vertex_colors=o3d.utility.Vector3dVector(c); m=m.merge_close_vertices(.04); m.remove_degenerate_triangles(); m.remove_duplicated_triangles(); m=m.simplify_quadric_decimation(cible,boundary_weight=3.); m.remove_unreferenced_vertices()
    return np.asarray(m.vertices),np.asarray(m.triangles),np.asarray(m.vertex_colors),PN,PC
def rendu(v,i,vues,f,col=None):
    sc=o3d.t.geometry.RaycastingScene(); sc.add_triangles(o3d.core.Tensor(v.astype(np.float32)),o3d.core.Tensor(i.astype(np.uint32))); n=np.cross(v[i[:,1]]-v[i[:,0]],v[i[:,2]]-v[i[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; O_=[]
    for s,l,h,s2,l2,h2,fov in vues:
        def w(s,l,h): X,Z,tx,tz=frame(G,np.array([float(s)])); return np.array([X[0]-tz[0]*l,h,Z[0]+tx[0]*l])
        r=sc.create_rays_pinhole(fov,w(s2,l2,h2),w(s,l,h),[0,1,0],900,520); a=sc.cast_rays(r); p=a['primitive_ids'].numpy(); ok=a['t_hit'].numpy()<1e6; N=n[np.where(ok,p,0)]; L=np.array([.5,.7,.35]);L/=np.linalg.norm(L); q=np.abs(N@L)*150+60+30*N[...,1]; im=np.repeat(np.where(ok,q,20)[...,None],3,2)
        if col is not None: im=np.where(ok[...,None],col[np.where(ok,p,0)]*q[...,None]/200,20)
        im=im[::-1,::-1]; O_.append(np.clip(im,0,255).astype(np.uint8))
    import cv2; cv2.imwrite(f,np.vstack([np.hstack(O_[k:k+2]) for k in range(0,len(O_),2)]))
VUES=[(1960,5,11,2110,-70,22,40),(2035,5,12,2110,-70,20,75),(2090,5,12,2140,-60,20,85),(2150,5,12,2180,-60,20,85)]
if __name__=='__main__':
    v,i,c,PN,PC=net(int(sys.argv[1]) if len(sys.argv)>1 else 9000); print(len(v),len(i)); rendu(v,i,VUES,'/tmp/m.jpg'); rendu(v,i,VUES,'/tmp/n.jpg',c[i].mean(1)*255*1.3); np.savez('/tmp/mus5.npz',v=v,i=i,c=c)
