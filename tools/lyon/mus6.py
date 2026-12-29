from imm import *
import subprocess
z=np.load('/tmp/mus5.npz'); v,i,c=z['v'],z['i'],z['c']
n=np.cross(v[i[:,1]]-v[i[:,0]],v[i[:,2]]-v[i[:,0]]); A=np.linalg.norm(n,axis=1)+1e-12; n/=A[:,None]; ce=v[i].mean(1); from passe1 import sl
s,l=sl(ce[:,0],ce[:,2]); lum=c[i].mean((1,2))
# dessous : façade basse remplacée par des poteaux et un vide sombre
k=~((ce[:,1]<14.2)&(s>2118)&(np.abs(n[:,1])<.75))&~((ce[:,1]<10.4)&(s>2100)); i,n,ce,s,l,lum=i[k],n[k],ce[k],s[k],l[k],lum[k]
# groupes coplanaires : luminance moyenne par plan
key=np.round(np.c_[n*8,(ce*n).sum(1)[:,None]/2]).astype(int); _,g=np.unique(key,axis=0,return_inverse=True); g=g.ravel(); a=A[k]; L=np.bincount(g,lum*a)/np.bincount(g,a); lg=L[g]
verre=(s<2108)&(ce[:,1]<27)&(n[:,1]<.7)&(lg<.348); verre&=~((s>2066)&(np.abs(n@np.array([-.82,-.02,-.57]))>.965)); verre&=~((s>2084)&(ce[:,1]>13)); print('verre',a[verre].sum()/2,a.sum()/2)
S=Bati(); f=np.where(verre,F['verre'],F['serigraphie']); col=np.where(verre[:,None],[[40,54,66]],[[150,152,153]])
P=v[i].reshape(-1,3); N=np.repeat(n,3,0); C=np.repeat(np.c_[col,f*16+8],3,0); I=np.arange(len(P)).reshape(-1,3)
# socle et poteaux
S.g=0.; S.lat=lambda s:np.zeros(len(np.atleast_1d(s))); S.R=random.Random(3); be=(196,190,178)
def pt(s,l): X,Z,tx,tz=frame(G,np.array([float(s)])); return np.array([X[0]-tz[0]*l,Z[0]+tx[0]*l])
def mur3(a,b,y0,y1,c,f,out):   # paroi verticale entre deux points (s,l)
    p,q=pt(*a),pt(*b); P3=np.array([[p[0],y0,p[1]],[q[0],y0,q[1]],[q[0],y1,q[1]],[p[0],y1,p[1]]]); m=np.array([-(q-p)[1],0,(q-p)[0]]); m/=np.linalg.norm(m); o=pt(*out); 
    if m@np.array([o[0]-p[0],0,o[1]-p[1]])>0: m=-m
    T=[(0,1,2),(0,2,3)] if np.cross(P3[1]-P3[0],P3[2]-P3[0])@m>0 else [(0,2,1),(0,3,2)]; S.P.append(P3);S.N.append(np.tile([*m,S.R.random()],(4,1)));S.C.append(np.tile([*c,F[f]*16+8],(4,1)));S.I.append(np.array(T)+S.k);S.k+=4
def plat(Q,y,c,f,up=1):
    P3=np.array([[pt(*q)[0],y,pt(*q)[1]] for q in Q]); import mapbox_earcut as ec; T=ec.triangulate_float64(P3[:,[0,2]],np.array([len(P3)],np.uint32)).reshape(-1,3); d=np.cross(P3[T[:,1]]-P3[T[:,0]],P3[T[:,2]]-P3[T[:,0]])[:,1]; T=np.where((d*up<0)[:,None],T[:,::-1],T); S.P.append(P3);S.N.append(np.tile([0,up,0,0],(len(P3),1)));S.C.append(np.tile([*c,F[f]*16+8],(len(P3),1)));S.I.append(T+S.k);S.k+=len(P3)
Q=[(2034,-66),(2035,-57),(2046,-46.5),(2060,-41),(2158,-41),(2202,-45),(2212,-70),(2200,-110),(2176,-128),(2160,-124)]; mid=(2120,-75); yT=9.3
for a_,b_ in zip(Q,Q[1:]+Q[:1]):
    D=np.hypot(b_[0]-a_[0],b_[1]-a_[1]); nb=max(1,int(D/7)); q=lambda t:(a_[0]+(b_[0]-a_[0])*t,a_[1]+(b_[1]-a_[1])*t)
    for j in range(nb):
        t0,t1=j/nb,(j+1)/nb; mur3(q(t0),q(t1),.2,6.6,be,'beton',mid); mur3(q(t0),q(t1),7.5,yT+1.0,be,'beton',mid); e=.5/D*2; mur3(q(t0),q(min(1,t0+e)),6.6,7.5,be,'beton',mid)
    ins=lambda p,k:(p[0]+(mid[0]-p[0])*k,p[1]+(mid[1]-p[1])*k); mur3(ins(a_,.012),ins(b_,.012),6.6,7.5,(40,44,46),'sombre',mid); mur3(ins(b_,.006),ins(a_,.006),yT,yT+1.0,be,'beton',(a_[0]*2-mid[0],a_[1]*2-mid[1]))
plat(Q,yT,(204,198,186),'beton')
def poteau(s_,l_,y0,y1,r):
    m=12; c0=pt(s_,l_)
    for j in range(m):
        a,b=2*np.pi*j/m,2*np.pi*(j+1)/m; P3=np.array([[c0[0]+r*np.cos(a),y0,c0[1]+r*np.sin(a)],[c0[0]+r*np.cos(b),y0,c0[1]+r*np.sin(b)],[c0[0]+r*np.cos(b),y1,c0[1]+r*np.sin(b)],[c0[0]+r*np.cos(a),y1,c0[1]+r*np.sin(a)]]); mm=np.array([np.cos((a+b)/2),0,np.sin((a+b)/2)]); T=[(0,2,1),(0,3,2)] if np.cross(P3[1]-P3[0],P3[2]-P3[0])@mm<0 else [(0,1,2),(0,2,3)]; S.P.append(P3);S.N.append(np.tile([*mm,0],(4,1)));S.C.append(np.tile([*be,F['beton']*16+8],(4,1)));S.I.append(np.array(T)+S.k);S.k+=4
import open3d as o3d
sc=o3d.t.geometry.RaycastingScene(); sc.add_triangles(o3d.core.Tensor(v.astype(np.float32)),o3d.core.Tensor(i.astype(np.uint32)))
def ciel(s_,l_): p=pt(s_,l_); t=sc.cast_rays(o3d.core.Tensor([[p[0],yT+.3,p[1],0,1,0]],dtype=o3d.core.float32))['t_hit'].numpy()[0]; return yT+.3+float(t) if np.isfinite(t) else None
nb=0
for s_,l_ in((2124,-50),(2124,-68),(2126,-88),(2142,-52),(2142,-72),(2144,-96),(2160,-50),(2160,-70),(2162,-92),(2178,-56),(2180,-76),(2180,-100),(2196,-58),(2198,-74)):
    y=ciel(s_,l_)
    if y and y-yT>1.5: poteau(s_,l_,yT,y+.4,.75); nb+=1
print('poteaux',nb)
for a_,b_ in(((2120,-52),(2176,-60)),((2176,-60),(2178,-96)),((2120,-52),(2120,-100))): mur3(a_,b_,yT,15.5,(34,42,48),'verre',(2150,-80))
P=np.r_[P,np.concatenate(S.P)];Nq=np.r_[np.c_[N,np.repeat(np.random.default_rng(1).random(len(i)),3)*0],np.concatenate(S.N)]; C=np.r_[C,np.concatenate(S.C)]; I=np.r_[I,np.concatenate(S.I)+len(i)*3]
def ecrit(f,v,n,col,i):
    lo=v.min(0);ex=(v.max(0)-lo).clip(1e-3);nv=len(v);p=np.zeros((nv,4),np.uint16);p[:,:3]=np.round((v-lo)/ex*65535); n3=n[:,:3]*ex; n3/=np.linalg.norm(n3,axis=1,keepdims=True)+1e-12; nn=np.zeros((nv,4),np.int8);nn[:,:3]=np.round(n3*127);nn[:,3]=np.round(np.clip(n[:,3],0,1)*127)
    open(f,'wb').write(np.array([nv,i.size],np.uint32).tobytes()+np.r_[lo,ex].astype('<f4').tobytes()+p.tobytes()+nn.tobytes()+col.astype(np.uint8).tobytes()+i.astype(np.uint16 if nv<65536 else np.uint32).tobytes())
if __name__=='__main__':
    ecrit(OUT+'imusee.bin',P,Nq,C,I); A_='/home/claude/periph-rush/assets/lyon/'; subprocess.run(['node','pack.mjs',OUT+'imusee.bin',A_+'imusee.mo'],cwd='/tmp/k',check=True); print(len(P),len(I)); 
    for f_ in(OUT+'fmusee.bin',OUT+'fmusee.png',A_+'fmusee.mo',A_+'fmusee.ktx2'):
        if os.path.exists(f_): os.rename(f_,'/home/claude/lyon/anciens_v/'+('A_' if 'assets' in f_ else '')+os.path.basename(f_))
