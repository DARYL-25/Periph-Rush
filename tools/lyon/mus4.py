from mus3 import *
import open3d as o3d, time
def plans(K=260,it=14):
    v,i,c=brut(); s,l=sl(v[:,0],v[:,2]); ce=v[i].mean(1); cs,cl=s[i].mean(1),l[i].mean(1)
    n=np.cross(v[i[:,1]]-v[i[:,0]],v[i[:,2]]-v[i[:,0]]); m=(ce[:,1]>9.35)&(cs>2036)&(cs<2222)&~((cs>2175)&(cl>-41)&(cl<-28)&(ce[:,1]<11))&~((ce[:,1]<11.5)&(cl>-36)&(cs<2140)); i=i[m]
    M=o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(v),o3d.utility.Vector3iVector(i)); M.vertex_colors=o3d.utility.Vector3dVector(c/255.); M.remove_unreferenced_vertices(); M=M.simplify_quadric_decimation(120000); M.remove_degenerate_triangles(); M.remove_duplicated_triangles(); M.remove_unreferenced_vertices()
    lab,cnt,_=M.cluster_connected_triangles(); lab=np.asarray(lab);cnt=np.asarray(cnt); M.remove_triangles_by_mask(cnt[lab]<250); M.remove_unreferenced_vertices()
    v=np.asarray(M.vertices).copy(); i=np.asarray(M.triangles).copy(); c=np.asarray(M.vertex_colors); print(len(v),len(i),flush=True)
    N=np.cross(v[i[:,1]]-v[i[:,0]],v[i[:,2]]-v[i[:,0]]); A=np.linalg.norm(N,axis=1); N/=A[:,None]+1e-12; A/=2; C=v[i].mean(1); nt=len(i)
    e=np.sort(np.r_[i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]],1); t=np.tile(np.arange(nt),3); o=np.lexsort((e[:,1],e[:,0])); e,t=e[o],t[o]; same=(e[1:]==e[:-1]).all(1); a,b=t[:-1][same],t[1:][same]; nb=[[] for _ in range(nt)]
    for p,q in zip(a,b): nb[p].append(q);nb[q].append(p)
    # germes : croissance gloutonne sur les plus grands triangles
    lab=np.full(nt,-1); PN=[];PC=[]
    od=np.argsort(-A)
    for q in od:
        if lab[q]>=0: continue
        if A[q]<.02: break
        L=len(PN); st=[q]; lab[q]=L; n0=N[q].copy(); s_=N[q]*A[q]; cc=C[q].copy()
        while st:
            x=st.pop()
            for y in nb[x]:
                if lab[y]<0 and N[y]@n0>.955 and abs((C[y]-cc)@n0)<.35: lab[y]=L; st.append(y); s_=s_+N[y]*A[y]; n0=s_/np.linalg.norm(s_)
        PN.append(n0);PC.append(cc)
    ar=np.bincount(lab[lab>=0],A[lab>=0],minlength=len(PN)); keep=np.argsort(-ar)[:K]; print('régions',len(PN),'aire K',ar[keep].sum()/A.sum(),ar[keep][-1],flush=True)
    seeds=[]; 
    for k in keep: j=np.where(lab==k)[0]; seeds.append((j,None))
    PN=[];PC=[]
    for j,_ in seeds: w=A[j]; PN.append((N[j]*w[:,None]).sum(0)); PN[-1]/=np.linalg.norm(PN[-1]); PC.append((C[j]*w[:,None]).sum(0)/w.sum())
    PN=np.array(PN);PC=np.array(PC); Lb=None
    for z in range(it):
        t0=time.time(); err=lambda t,k:A[t]*(((N[t]-PN[k])**2).sum()+.10*min(4,((C[t]-PC[k])@PN[k])**2)); lab2=np.full(nt,-1); H=[]
        for k in range(len(PN)):
            j=seeds[k][0]; q=j[np.argmin(((N[j]-PN[k])**2).sum(1)+.05*np.abs((C[j]-PC[k])@PN[k]))]; H.append((0.,int(q),k))
        heapq.heapify(H)
        while H:
            d,q,k=heapq.heappop(H)
            if lab2[q]>=0: continue
            lab2[q]=k
            for y in nb[q]:
                if lab2[y]<0: heapq.heappush(H,(err(y,k),y,k))
        ch=1 if Lb is None else (lab2!=Lb).mean(); Lb=lab2; S2=[];Pn=[];Pc=[]
        for k in range(len(PN)):
            j=np.where(lab2==k)[0]
            if len(j)<3: continue
            w=A[j]; n_=(N[j]*w[:,None]).sum(0); n_/=np.linalg.norm(n_)+1e-9; S2.append((j,None));Pn.append(n_);Pc.append((C[j]*w[:,None]).sum(0)/w.sum())
        mp={}; seeds=S2;PN=np.array(Pn);PC=np.array(Pc); lab3=np.full(nt,-1)
        for k,(j,_) in enumerate(seeds): lab3[j]=k
        Lb=lab3; print(z,round(ch,4),len(PN),round(time.time()-t0,1),flush=True)
        if ch<.004: break
    np.savez('/tmp/mus4.npz',v=v,i=i,c=c,lab=Lb,PN=PN,PC=PC)
if __name__=='__main__': plans()
