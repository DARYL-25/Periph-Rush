import sys,re
src=open('juge.py').read().split("G=collections.OrderedDict()")[0].replace("LV=sys.argv[1]","LV=sys.argv[1]").replace("juge(P,T,C,off,idx,x0,z0,nx,nz,CE)\nnp.save(f'juge{LV}.npy',O)","np.load(f'juge{LV}.npy')")
exec(src)
H={}
for r,p,o in zip(R,P,O):
    if o[2]<=0 or r[1][0]!='N': continue
    x,y,z,a,L,W=p; y=max(y,o[3]) if len(o)>3 and 0 else y; fx,fz=np.sin(a),np.cos(a); rx,rz=fz,-fx; seen=set()
    for i in range(int((x-3-x0)//CE),int((x+3-x0)//CE)+1):
        for j in range(int((z-3-z0)//CE),int((z+3-z0)//CE)+1):
            if 0<=i<nx and 0<=j<nz: seen.update(idx[off[j*nx+i]:off[j*nx+i+1]])
    for t in seen:
        c=C[t]
        if c not in(4,5,6,7): continue
        # échantillons du triangle dans la caisse
        u=np.random.default_rng(1).random((60,2)); m=u.sum(1)>1; u[m]=1-u[m]; q=T[t,0]+u[:,:1]*(T[t,1]-T[t,0])+u[:,1:]*(T[t,2]-T[t,0]); d=q-[x,y,z]; f=d[:,0]*fx+d[:,2]*fz; l=d[:,0]*rx+d[:,2]*rz; k=(np.abs(f)<L/2-.12)&(np.abs(l)<W/2-.1)&(d[:,1]>.35)&(d[:,1]<1.3)
        if not k.any(): continue
        g=T[t].mean(0); key=(r[1] if r[1][0]!='N' or 'b:' in r[1] else 'N',c,round(g[0]/4)*4,round(g[2]/4)*4); e=H.setdefault(key,[set(),0,[],set(),r[2]]); e[0].add(r[0]); e[3].add(int(t)); w=np.abs(l[k]).min(); 
        if W/2-w>e[1]: e[1]=W/2-w
        s=np.sign(l[k][np.abs(l[k]).argmin()]); e[2].append(s)
for k,e in sorted(H.items(),key=lambda q:(q[0][0],q[0][2])):
    tt=T[list(e[3])]; print(k,'voitures',len(e[0]),'pénètre %.2f'%e[1],'côté %+.0f'%np.sign(np.mean(e[2])),'y %.1f–%.1f'%(tt[...,1].min(),tt[...,1].max()),'tri',len(e[3]),'s %.0f'%e[4])
